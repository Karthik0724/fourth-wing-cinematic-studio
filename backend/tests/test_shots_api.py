import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from db_models.chapter import Chapter  # noqa: F401
from db_models.project import Project  # noqa: F401
from db_models.scene import Scene  # noqa: F401
from db_models.shot import Shot  # noqa: F401

TEST_ENGINE = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=TEST_ENGINE, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=TEST_ENGINE)
    Base.metadata.create_all(bind=TEST_ENGINE)
    try:
        yield
    finally:
        Base.metadata.drop_all(bind=TEST_ENGINE)
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


def create_scene():
    project = client.post("/api/projects", json={"title": "Shot API project"})
    assert project.status_code == 201
    chapter = client.post(
        f"/api/projects/{project.json()['id']}/chapters",
        json={"title": "Chapter One", "chapter_number": 1},
    )
    assert chapter.status_code == 201
    scene = client.post(
        f"/api/chapters/{chapter.json()['id']}/scenes",
        json={"title": "The Arrival", "scene_number": 1},
    )
    assert scene.status_code == 201
    return scene.json()


def test_shot_crud_ordering_and_cinematography_fields():
    scene = create_scene()
    scene_id = scene["id"]
    second = client.post(
        f"/api/scenes/{scene_id}/shots",
        json={
            "shot_number": 2, "title": "Close-up reaction",
            "shot_type": "Close-up", "camera_angle": "Eye-level",
            "camera_movement": "Slow dolly-in", "composition": "Face on right third",
            "duration_seconds": 4.5, "focal_length_mm": 85,
            "lens_notes": "Shallow depth of field",
        },
    )
    first = client.post(
        f"/api/scenes/{scene_id}/shots",
        json={"shot_number": 1, "title": "Establishing shot", "focal_length_mm": 24},
    )
    assert second.status_code == 201
    assert first.status_code == 201
    assert second.json()["focal_length_mm"] == 85

    listed = client.get(f"/api/scenes/{scene_id}/shots")
    assert listed.status_code == 200
    assert [item["shot_number"] for item in listed.json()] == [1, 2]

    shot_id = second.json()["id"]
    fetched = client.get(f"/api/shots/{shot_id}")
    assert fetched.status_code == 200
    assert fetched.json()["lens_notes"] == "Shallow depth of field"

    updated = client.patch(
        f"/api/shots/{shot_id}",
        json={"title": "Reaction insert", "duration_seconds": 3.0},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Reaction insert"
    assert updated.json()["duration_seconds"] == 3.0

    assert client.delete(f"/api/shots/{shot_id}").status_code == 204
    assert client.get(f"/api/shots/{shot_id}").status_code == 404


def test_shot_validation_duplicate_and_missing_scene():
    scene = create_scene()
    scene_id = scene["id"]
    assert client.post(
        f"/api/scenes/{scene_id}/shots",
        json={"shot_number": 0, "title": "Invalid"},
    ).status_code == 422
    assert client.post(
        f"/api/scenes/{scene_id}/shots",
        json={"shot_number": 1, "title": "   "},
    ).status_code == 422
    assert client.post(
        f"/api/scenes/{scene_id}/shots",
        json={"shot_number": 1, "title": "One", "focal_length_mm": 0},
    ).status_code == 422

    created = client.post(
        f"/api/scenes/{scene_id}/shots",
        json={"shot_number": 1, "title": "One"},
    )
    assert created.status_code == 201
    duplicate = client.post(
        f"/api/scenes/{scene_id}/shots",
        json={"shot_number": 1, "title": "Duplicate"},
    )
    assert duplicate.status_code == 409
    missing_id = "00000000-0000-0000-0000-000000000001"
    assert client.get(f"/api/scenes/{missing_id}/shots").status_code == 404


def test_shot_conflict_on_update_and_missing_records():
    scene = create_scene()
    scene_id = scene["id"]
    one = client.post(
        f"/api/scenes/{scene_id}/shots",
        json={"shot_number": 1, "title": "One"},
    ).json()
    client.post(
        f"/api/scenes/{scene_id}/shots",
        json={"shot_number": 2, "title": "Two"},
    )
    assert client.patch(
        f"/api/shots/{one['id']}", json={"shot_number": 2}
    ).status_code == 409

    missing_id = "00000000-0000-0000-0000-000000000001"
    assert client.get(f"/api/shots/{missing_id}").status_code == 404
    assert client.patch(
        f"/api/shots/{missing_id}", json={"title": "Missing"}
    ).status_code == 404
    assert client.delete(f"/api/shots/{missing_id}").status_code == 404


def test_deleting_scene_cascades_to_shots():
    scene = create_scene()
    shot = client.post(
        f"/api/scenes/{scene['id']}/shots",
        json={"shot_number": 1, "title": "Cascade test"},
    ).json()
    assert client.delete(f"/api/scenes/{scene['id']}").status_code == 204
    assert client.get(f"/api/shots/{shot['id']}").status_code == 404
