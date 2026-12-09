from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from db_models.chapter import Chapter
from db_models.project import Project
from schemas.chapters import ChapterCreate, ChapterRead, ChapterUpdate

project_chapters_router = APIRouter(
    prefix="/api/projects/{project_id}/chapters",
    tags=["chapters"],
)
chapters_router = APIRouter(prefix="/api/chapters", tags=["chapters"])


@project_chapters_router.post(
    "",
    response_model=ChapterRead,
    status_code=status.HTTP_201_CREATED,
)
def create_chapter(
    project_id: UUID,
    payload: ChapterCreate,
    db: Session = Depends(get_db),
):
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")

    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Chapter title cannot be blank.")

    chapter = Chapter(
        project_id=project_id,
        title=title,
        chapter_number=payload.chapter_number,
        summary=payload.summary,
    )
    db.add(chapter)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A chapter with this number already exists in the project.",
        )
    db.refresh(chapter)
    return chapter


@project_chapters_router.get("", response_model=list[ChapterRead])
def list_project_chapters(
    project_id: UUID,
    db: Session = Depends(get_db),
):
    if db.get(Project, project_id) is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    return db.scalars(
        select(Chapter)
        .where(Chapter.project_id == project_id)
        .order_by(Chapter.chapter_number)
    ).all()


@chapters_router.get("/{chapter_id}", response_model=ChapterRead)
def get_chapter(chapter_id: UUID, db: Session = Depends(get_db)):
    chapter = db.get(Chapter, chapter_id)
    if chapter is None:
        raise HTTPException(status_code=404, detail="Chapter not found.")
    return chapter


@chapters_router.patch("/{chapter_id}", response_model=ChapterRead)
def update_chapter(
    chapter_id: UUID,
    payload: ChapterUpdate,
    db: Session = Depends(get_db),
):
    chapter = db.get(Chapter, chapter_id)
    if chapter is None:
        raise HTTPException(status_code=404, detail="Chapter not found.")

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="At least one field must be provided.")
    if "title" in changes:
        title = (changes["title"] or "").strip()
        if not title:
            raise HTTPException(status_code=422, detail="Chapter title cannot be blank.")
        changes["title"] = title

    for field, value in changes.items():
        setattr(chapter, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A chapter with this number already exists in the project.",
        )
    db.refresh(chapter)
    return chapter


@chapters_router.delete("/{chapter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chapter(chapter_id: UUID, db: Session = Depends(get_db)):
    chapter = db.get(Chapter, chapter_id)
    if chapter is None:
        raise HTTPException(status_code=404, detail="Chapter not found.")
    db.delete(chapter)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
