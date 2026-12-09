from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from db_models.scene import Scene
from db_models.shot import Shot
from schemas.shots import ShotCreate, ShotRead, ShotUpdate

scene_shots_router = APIRouter(prefix="/api/scenes/{scene_id}/shots", tags=["shots"])
shots_router = APIRouter(prefix="/api/shots", tags=["shots"])


@scene_shots_router.post("", response_model=ShotRead, status_code=status.HTTP_201_CREATED)
def create_shot(scene_id: UUID, payload: ShotCreate, db: Session = Depends(get_db)):
    if db.get(Scene, scene_id) is None:
        raise HTTPException(status_code=404, detail="Scene not found.")
    shot = Shot(scene_id=scene_id, **payload.model_dump())
    db.add(shot)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A shot with this number already exists in the scene.")
    db.refresh(shot)
    return shot


@scene_shots_router.get("", response_model=list[ShotRead])
def list_scene_shots(scene_id: UUID, db: Session = Depends(get_db)):
    if db.get(Scene, scene_id) is None:
        raise HTTPException(status_code=404, detail="Scene not found.")
    return db.scalars(
        select(Shot).where(Shot.scene_id == scene_id).order_by(Shot.shot_number)
    ).all()


@shots_router.get("/{shot_id}", response_model=ShotRead)
def get_shot(shot_id: UUID, db: Session = Depends(get_db)):
    shot = db.get(Shot, shot_id)
    if shot is None:
        raise HTTPException(status_code=404, detail="Shot not found.")
    return shot


@shots_router.patch("/{shot_id}", response_model=ShotRead)
def update_shot(shot_id: UUID, payload: ShotUpdate, db: Session = Depends(get_db)):
    shot = db.get(Shot, shot_id)
    if shot is None:
        raise HTTPException(status_code=404, detail="Shot not found.")
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="At least one field must be provided.")
    for field, value in changes.items():
        setattr(shot, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A shot with this number already exists in the scene.")
    db.refresh(shot)
    return shot


@shots_router.delete("/{shot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_shot(shot_id: UUID, db: Session = Depends(get_db)):
    shot = db.get(Shot, shot_id)
    if shot is None:
        raise HTTPException(status_code=404, detail="Shot not found.")
    db.delete(shot)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
