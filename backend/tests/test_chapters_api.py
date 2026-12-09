import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from db_models.chapter import Chapter  # noqa: F401
from db_models.project import Project  # noqa: F401

TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    bind=TEST_ENGINE,
    autoflush=False,
    autocommit=False,
)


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
    # Each test module owns a separate in-memory database. Reapply its
    # dependency override for every test because FastAPI's overrides are global.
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


def create_project(title="Chapter API test project"):
    response = client.post("/api/projects", json={"title": title})
    assert response.status_code == 201
    return response.json()


def test_chapter_crud_and_ordering():
    project = create_project()
    project_id = project["id"]

    second = client.post(
        f"/api/projects/{project_id}/chapters",
        json={"title": "  Chapter Two  ", "chapter_number": 2, "summary": "Second"},
    )
    first = client.post(
        f"/api/projects/{project_id}/chapters",
        json={"title": "Chapter One", "chapter_number": 1},
    )
    assert second.status_code == 201
    assert second.json()["title"] == "Chapter Two"
    assert first.status_code == 201

    listed = client.get(f"/api/projects/{project_id}/chapters")
    assert listed.status_code == 200
    assert [item["chapter_number"] for item in listed.json()] == [1, 2]

    chapter_id = first.json()["id"]
    fetched = client.get(f"/api/chapters/{chapter_id}")
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Chapter One"

    updated = client.patch(
        f"/api/chapters/{chapter_id}",
        json={"title": "Opening Chapter", "summary": "Updated summary"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Opening Chapter"
    assert updated.json()["summary"] == "Updated summary"

    deleted = client.delete(f"/api/chapters/{chapter_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/chapters/{chapter_id}").status_code == 404


def test_chapter_validation_and_missing_records():
    project = create_project()
    project_id = project["id"]

    assert client.post(
        f"/api/projects/{project_id}/chapters",
        json={"title": "   ", "chapter_number": 1},
    ).status_code == 422
    assert client.post(
        f"/api/projects/{project_id}/chapters",
        json={"title": "Chapter Zero", "chapter_number": 0},
    ).status_code == 422

    created = client.post(
        f"/api/projects/{project_id}/chapters",
        json={"title": "Chapter One", "chapter_number": 1},
    )
    assert created.status_code == 201

    duplicate = client.post(
        f"/api/projects/{project_id}/chapters",
        json={"title": "Duplicate", "chapter_number": 1},
    )
    assert duplicate.status_code == 409

    missing_id = "00000000-0000-0000-0000-000000000001"
    assert client.get(f"/api/projects/{missing_id}/chapters").status_code == 404
    assert client.get(f"/api/chapters/{missing_id}").status_code == 404
    assert client.patch(
        f"/api/chapters/{missing_id}", json={"title": "Missing"}
    ).status_code == 404
    assert client.delete(f"/api/chapters/{missing_id}").status_code == 404


def test_chapter_number_conflict_on_update():
    project = create_project()
    project_id = project["id"]
    one = client.post(
        f"/api/projects/{project_id}/chapters",
        json={"title": "One", "chapter_number": 1},
    ).json()
    client.post(
        f"/api/projects/{project_id}/chapters",
        json={"title": "Two", "chapter_number": 2},
    )

    conflict = client.patch(
        f"/api/chapters/{one['id']}",
        json={"chapter_number": 2},
    )
    assert conflict.status_code == 409
