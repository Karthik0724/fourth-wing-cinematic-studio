import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from db_models.project import Project  # noqa: F401

TEST_ENGINE = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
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

def test_project_crud():
    created = client.post("/api/projects", json={"title": "  My cinematic project  ", "description": "A test project"})
    assert created.status_code == 201
    project = created.json()
    assert project["title"] == "My cinematic project"
    assert project["status"] == "draft"
    project_id = project["id"]

    listed = client.get("/api/projects")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    fetched = client.get(f"/api/projects/{project_id}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == project_id

    updated = client.patch(f"/api/projects/{project_id}", json={"status": "in_production"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "in_production"

    assert client.delete(f"/api/projects/{project_id}").status_code == 204
    assert client.get(f"/api/projects/{project_id}").status_code == 404

def test_project_validation_and_missing_records():
    assert client.post("/api/projects", json={"title": "   "}).status_code == 422
    missing_id = "00000000-0000-0000-0000-000000000001"
    assert client.get(f"/api/projects/{missing_id}").status_code == 404
    assert client.patch(f"/api/projects/{missing_id}", json={"title": "New"}).status_code == 404
    assert client.delete(f"/api/projects/{missing_id}").status_code == 404
