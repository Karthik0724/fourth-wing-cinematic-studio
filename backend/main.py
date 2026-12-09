# backend/main.py
import json
import re
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from models import BookManifest, PipelineStatus
from pipeline.text_extractor import extract_pages
from pipeline.runner import run_pipeline
from utils.logger import configure_logging, get_logger
from routers.projects import router as projects_router
from routers.chapters import chapters_router, project_chapters_router
from routers.scenes import chapter_scenes_router, scenes_router
from routers.shots import scene_shots_router, shots_router

configure_logging(settings.log_dir, settings.log_level)
logger = get_logger("main")

# Ensure required directories exist before StaticFiles mounts them
settings.output_dir.mkdir(parents=True, exist_ok=True)
settings.demo_data_dir.mkdir(parents=True, exist_ok=True)
settings.log_dir.mkdir(parents=True, exist_ok=True)

# In-memory job store — maps book_id → PipelineStatus
# Mutations from the background runner task are visible here immediately
# (single-threaded asyncio event loop; no locking needed)
job_store: dict[str, PipelineStatus] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("storyverse_started", demo_mode=settings.demo_mode)
    yield
    logger.info("storyverse_shutdown")


app = FastAPI(title="Cinematic Studio API", version="1.1.0", lifespan=lifespan)
app.include_router(projects_router)
app.include_router(project_chapters_router)
app.include_router(chapters_router)
app.include_router(chapter_scenes_router)
app.include_router(scenes_router)
app.include_router(scene_shots_router)
app.include_router(shots_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated and demo files as static assets
app.mount("/outputs", StaticFiles(directory=str(settings.output_dir)), name="outputs")
app.mount("/demo", StaticFiles(directory=str(settings.demo_data_dir)), name="demo")


# ── Health ───────────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {"status": "ok", "demo_mode": settings.demo_mode}


# ── Book catalogue ───────────────────────────────────────────────────────────

@app.get("/api/books")
async def list_books():
    books: set[str] = set()
    for d in settings.demo_data_dir.iterdir():
        if d.is_dir() and not d.name.startswith("."):
            books.add(d.name)
    for d in settings.output_dir.iterdir():
        if d.is_dir() and not d.name.startswith("."):
            books.add(d.name)
    return {"books": sorted(books)}


@app.get("/api/book/{book_id}", response_model=BookManifest)
async def get_book(book_id: str):
    # Check generated outputs first, then fall back to demo data
    for base in (settings.output_dir, settings.demo_data_dir):
        manifest_path = base / book_id / "manifest.json"
        if manifest_path.exists():
            return BookManifest(**json.loads(manifest_path.read_text()))
    raise HTTPException(404, f"Book '{book_id}' not found")


# ── Upload ───────────────────────────────────────────────────────────────────

@app.post("/api/upload")
async def upload_book(
    file: UploadFile = File(...),
    title: str = Form(...),
):
    """
    Accepts a PDF or TXT storybook file plus a human-readable title.
    Extracts page texts, creates the book directory, registers the job.
    Returns {book_id, total_pages} — caller must then POST /generate to start.
    """
    filename = file.filename or ""
    if not filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(400, "Only PDF or TXT files are accepted.")

    # URL-safe, human-readable book_id with collision-resistant timestamp suffix
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower().strip()).strip("_")
    book_id = f"{slug}_{int(time.time())}"

    book_dir = settings.output_dir / book_id
    book_dir.mkdir(parents=True, exist_ok=True)

    file_bytes = await file.read()
    try:
        page_texts = extract_pages(file_bytes, filename, book_dir)
    except ValueError as e:
        book_dir.rmdir()  # clean up empty dir on extraction failure
        raise HTTPException(422, str(e))

    status = PipelineStatus(
        book_id=book_id,
        title=title.strip(),
        status="queued",
        current_step="queued",
        pages_complete=0,
        total_pages=len(page_texts),
    )
    job_store[book_id] = status

    logger.info("upload_complete", book_id=book_id, pages=len(page_texts))
    return {"book_id": book_id, "total_pages": len(page_texts)}


# ── Pipeline control ─────────────────────────────────────────────────────────

@app.post("/api/books/{book_id}/generate")
async def generate_book(book_id: str, background_tasks: BackgroundTasks):
    """Starts the AI pipeline as a background task. Idempotent if already running."""
    if book_id not in job_store:
        raise HTTPException(404, f"No upload found for '{book_id}'. Upload the file first.")

    status = job_store[book_id]
    if status.status == "running":
        return {"book_id": book_id, "status": "already_running"}
    if status.status == "complete":
        return {"book_id": book_id, "status": "already_complete"}

    book_dir = settings.output_dir / book_id
    texts_path = book_dir / "page_texts.json"
    if not texts_path.exists():
        raise HTTPException(500, "page_texts.json missing — re-upload the file.")

    texts_dict: dict[str, str] = json.loads(texts_path.read_text())
    page_texts = [texts_dict[str(i)] for i in range(1, len(texts_dict) + 1)]

    status.status = "running"
    status.current_step = "starting"
    background_tasks.add_task(run_pipeline, status, book_dir, page_texts)

    logger.info("pipeline_started", book_id=book_id, pages=len(page_texts))
    return {"book_id": book_id, "status": "running"}


@app.get("/api/books/{book_id}/status", response_model=PipelineStatus)
async def get_status(book_id: str):
    """Returns live pipeline status for a book being generated."""
    if book_id not in job_store:
        # If there's a manifest on disk, it already completed (possibly from a previous run)
        manifest_path = settings.output_dir / book_id / "manifest.json"
        if manifest_path.exists():
            return PipelineStatus(
                book_id=book_id,
                status="complete",
                current_step="complete",
                pages_complete=0,
                total_pages=0,
            )
        raise HTTPException(404, f"No job found for '{book_id}'.")
    return job_store[book_id]
