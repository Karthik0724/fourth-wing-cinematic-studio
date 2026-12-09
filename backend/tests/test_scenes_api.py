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

TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=TEST_ENGINE, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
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


def create_chapter():
    project = client.post("/api/projects", json={"title": "Scene API project"})
    assert project.status_code == 201
    chapter = client.post(
        f"/api/projects/{project.json()['id']}/chapters",
        json={"title": "Chapter One", "chapter_number": 1},
    )
    assert chapter.status_code == 201
    return chapter.json()


def test_scene_crud_and_ordering():
    chapter = create_chapter()
    chapter_id = chapter["id"]

    second = client.post(
        f"/api/chapters/{chapter_id}/scenes",
        json={
            "title": "The Arrival",
            "scene_number": 2,
            "location": "Outer courtyard",
            "mood": "Foreboding",
        },
    )
    first = client.post(
        f"/api/chapters/{chapter_id}/scenes",
        json={"title": "Opening", "scene_number": 1, "summary": "Establish the setting"},
    )
    assert second.status_code == 201
    assert first.status_code == 201

    listed = client.get(f"/api/chapters/{chapter_id}/scenes")
    assert listed.status_code == 200
    assert [scene["scene_number"] for scene in listed.json()] == [1, 2]

    scene_id = second.json()["id"]
    fetched = client.get(f"/api/scenes/{scene_id}")
    assert fetched.status_code == 200
    assert fetched.json()["location"] == "Outer courtyard"

    updated = client.patch(
        f"/api/scenes/{scene_id}",
        json={"title": "The Unexpected Arrival", "mood": "Tense"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "The Unexpected Arrival"
    assert updated.json()["mood"] == "Tense"

    deleted = client.delete(f"/api/scenes/{scene_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/scenes/{scene_id}").status_code == 404


def test_scene_validation_and_duplicate_number():
    chapter = create_chapter()
    chapter_id = chapter["id"]

    assert client.post(
        f"/api/chapters/{chapter_id}/scenes",
        json={"title": "   ", "scene_number": 1},
    ).status_code == 422
    assert client.post(
        f"/api/chapters/{chapter_id}/scenes",
        json={"title": "Zero", "scene_number": 0},
    ).status_code == 422

    created = client.post(
        f"/api/chapters/{chapter_id}/scenes",
        json={"title": "One", "scene_number": 1},
    )
    assert created.status_code == 201
    duplicate = client.post(
        f"/api/chapters/{chapter_id}/scenes",
        json={"title": "Duplicate", "scene_number": 1},
    )
    assert duplicate.status_code == 409


def test_scene_missing_chapter_and_conflict_on_update():
    chapter = create_chapter()
    chapter_id = chapter["id"]
    one = client.post(
        f"/api/chapters/{chapter_id}/scenes",
        json={"title": "One", "scene_number": 1},
    ).json()
    client.post(
        f"/api/chapters/{chapter_id}/scenes",
        json={"title": "Two", "scene_number": 2},
    )

    missing_id = "00000000-0000-0000-0000-000000000001"
    assert client.get(f"/api/chapters/{missing_id}/scenes").status_code == 404

    conflict = client.patch(
        f"/api/scenes/{one['id']}",
        json={"scene_number": 2},
    )
    assert conflict.status_code == 409
    assert client.get(f"/api/scenes/{missing_id}").status_code == 404
    assert client.patch(f"/api/scenes/{missing_id}", json={"title": "Missing"}).status_code == 404
    assert client.delete(f"/api/scenes/{missing_id}").status_code == 404
