"""Live Neon PostgreSQL integration test.

Set DATABASE_URL to a Neon connection string and run Alembic migrations before
running this test. The test creates and deletes only its own uniquely named row.
"""
import os
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import get_db
from main import app

DATABASE_URL = os.getenv("DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not DATABASE_URL,
    reason="DATABASE_URL is not set; skipping live PostgreSQL integration test.",
)


@pytest.fixture
def neon_client():
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    testing_session_local = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override
        engine.dispose()


def test_neon_project_crud_persists_across_requests(neon_client):
    unique_title = f"Neon integration test {uuid.uuid4()}"
    project_id = None

    try:
        created = neon_client.post(
            "/api/projects",
            json={
                "title": unique_title,
                "description": "Automated Neon PostgreSQL integration test",
            },
        )
        assert created.status_code == 201, created.text
        project = created.json()
        project_id = project["id"]
        assert project["title"] == unique_title
        assert project["status"] == "draft"

        # A separate HTTP request obtains a fresh database session.
        fetched = neon_client.get(f"/api/projects/{project_id}")
        assert fetched.status_code == 200, fetched.text
        assert fetched.json()["title"] == unique_title

        listed = neon_client.get("/api/projects")
        assert listed.status_code == 200, listed.text
        assert any(item["id"] == project_id for item in listed.json())

        updated = neon_client.patch(
            f"/api/projects/{project_id}",
            json={"status": "in_production"},
        )
        assert updated.status_code == 200, updated.text
        assert updated.json()["status"] == "in_production"
    finally:
        if project_id:
            deleted = neon_client.delete(f"/api/projects/{project_id}")
            assert deleted.status_code in (204, 404), deleted.text
