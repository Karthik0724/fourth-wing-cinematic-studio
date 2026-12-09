from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from db_models.chapter import Chapter
from db_models.scene import Scene
from schemas.scenes import SceneCreate, SceneRead, SceneUpdate

chapter_scenes_router = APIRouter(
    prefix="/api/chapters/{chapter_id}/scenes",
    tags=["scenes"],
)
scenes_router = APIRouter(prefix="/api/scenes", tags=["scenes"])


@chapter_scenes_router.post(
    "", response_model=SceneRead, status_code=status.HTTP_201_CREATED
)
def create_scene(
    chapter_id: UUID,
    payload: SceneCreate,
    db: Session = Depends(get_db),
):
    if db.get(Chapter, chapter_id) is None:
        raise HTTPException(status_code=404, detail="Chapter not found.")

    scene = Scene(chapter_id=chapter_id, **payload.model_dump())
    db.add(scene)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A scene with this number already exists in the chapter.",
        )
    db.refresh(scene)
    return scene


@chapter_scenes_router.get("", response_model=list[SceneRead])
def list_chapter_scenes(chapter_id: UUID, db: Session = Depends(get_db)):
    if db.get(Chapter, chapter_id) is None:
        raise HTTPException(status_code=404, detail="Chapter not found.")
    return db.scalars(
        select(Scene)
        .where(Scene.chapter_id == chapter_id)
        .order_by(Scene.scene_number)
    ).all()


@scenes_router.get("/{scene_id}", response_model=SceneRead)
def get_scene(scene_id: UUID, db: Session = Depends(get_db)):
    scene = db.get(Scene, scene_id)
    if scene is None:
        raise HTTPException(status_code=404, detail="Scene not found.")
    return scene


@scenes_router.patch("/{scene_id}", response_model=SceneRead)
def update_scene(
    scene_id: UUID,
    payload: SceneUpdate,
    db: Session = Depends(get_db),
):
    scene = db.get(Scene, scene_id)
    if scene is None:
        raise HTTPException(status_code=404, detail="Scene not found.")

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="At least one field must be provided.")
    for field, value in changes.items():
        setattr(scene, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A scene with this number already exists in the chapter.",
        )
    db.refresh(scene)
    return scene


@scenes_router.delete("/{scene_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scene(scene_id: UUID, db: Session = Depends(get_db)):
    scene = db.get(Scene, scene_id)
    if scene is None:
        raise HTTPException(status_code=404, detail="Scene not found.")
    db.delete(scene)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
