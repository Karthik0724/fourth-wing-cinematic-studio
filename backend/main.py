# backend/main.py
import json
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import settings
from models import BookManifest
from utils.logger import configure_logging, get_logger

configure_logging(settings.log_dir, settings.log_level)
logger = get_logger("main")

# Ensure required directories exist before StaticFiles mounts them
settings.output_dir.mkdir(parents=True, exist_ok=True)
settings.demo_data_dir.mkdir(parents=True, exist_ok=True)
settings.log_dir.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("storyverse_started", demo_mode=settings.demo_mode)
    yield
    logger.info("storyverse_shutdown")


app = FastAPI(title="StoryVerse API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:4173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated files as static assets
app.mount("/outputs", StaticFiles(directory=str(settings.output_dir)), name="outputs")
app.mount("/demo", StaticFiles(directory=str(settings.demo_data_dir)), name="demo")


@app.get("/api/health")
async def health():
    return {"status": "ok", "demo_mode": settings.demo_mode}


@app.get("/api/books")
async def list_books():
    books = [d.name for d in settings.demo_data_dir.iterdir() if d.is_dir()]
    return {"books": books}


@app.get("/api/book/{book_id}", response_model=BookManifest)
async def get_book(book_id: str):
    if settings.demo_mode:
        manifest_path = settings.demo_data_dir / book_id / "manifest.json"
        if not manifest_path.exists():
            raise HTTPException(404, f"Book '{book_id}' not found in demo_data/")
        return BookManifest(**json.loads(manifest_path.read_text()))
    raise HTTPException(503, "Live generation not available in demo mode")
