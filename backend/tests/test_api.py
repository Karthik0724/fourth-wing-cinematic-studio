from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_returns_200():
    assert client.get("/api/health").status_code == 200


def test_health_includes_demo_mode():
    assert "demo_mode" in client.get("/api/health").json()


def test_unknown_book_returns_404():
    assert client.get("/api/book/nonexistent_xyz").status_code == 404


def test_list_books_returns_list():
    r = client.get("/api/books")
    assert r.status_code == 200
    assert isinstance(r.json()["books"], list)
