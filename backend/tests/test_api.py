import io
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app, job_store

client = TestClient(app)

# Short story with enough text to pass the 2-page minimum
_STORY = (
    "Once upon a time, a small rabbit named Peter lived with his mother in a cosy burrow under an old oak tree. "
    "He had three sisters, Flopsy, Mopsy, and Cottontail, and they all loved to play in the meadow together. "
    "One morning Peter decided to visit Mr. McGregor's garden despite his mother's strict warnings to stay away. "
    "He squeezed under the wooden gate and started eating the juicy lettuces and radishes he found there. "
    "Mr. McGregor spotted Peter and chased him all around the garden with a big rake in his hand. "
    "Peter ran as fast as he could and finally squeezed back under the gate and escaped to the meadow. "
    "He raced home and his mother put him to bed with chamomile tea while his sisters had a lovely supper. "
    "Peter learned a very important lesson that day and never went near Mr. McGregor's garden again."
)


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


def test_upload_txt_creates_job():
    job_store.clear()
    r = client.post(
        "/api/upload",
        data={"title": "Test Story"},
        files={"file": ("story.txt", io.BytesIO(_STORY.encode()), "text/plain")},
    )
    assert r.status_code == 200
    body = r.json()
    assert "book_id" in body
    assert body["total_pages"] >= 2
    assert body["book_id"] in job_store


def test_upload_bad_extension_returns_400():
    r = client.post(
        "/api/upload",
        data={"title": "Bad File"},
        files={"file": ("book.docx", io.BytesIO(b"content"), "application/octet-stream")},
    )
    assert r.status_code == 400


def test_upload_too_short_returns_422():
    r = client.post(
        "/api/upload",
        data={"title": "Tiny"},
        files={"file": ("tiny.txt", io.BytesIO(b"The end."), "text/plain")},
    )
    assert r.status_code == 422


def test_status_returns_queued_after_upload():
    job_store.clear()
    r = client.post(
        "/api/upload",
        data={"title": "Status Test"},
        files={"file": ("story.txt", io.BytesIO(_STORY.encode()), "text/plain")},
    )
    book_id = r.json()["book_id"]
    s = client.get(f"/api/books/{book_id}/status").json()
    assert s["status"] == "queued"
    assert s["book_id"] == book_id


def test_status_unknown_book_returns_404():
    assert client.get("/api/books/does_not_exist_xyz/status").status_code == 404


def test_generate_unknown_book_returns_404():
    assert client.post("/api/books/does_not_exist_xyz/generate").status_code == 404


def test_generate_starts_pipeline(tmp_path):
    """generate endpoint changes status to 'running' and returns running."""
    job_store.clear()
    # Upload first
    r = client.post(
        "/api/upload",
        data={"title": "Gen Test"},
        files={"file": ("story.txt", io.BytesIO(_STORY.encode()), "text/plain")},
    )
    book_id = r.json()["book_id"]

    # Mock run_pipeline so the background task doesn't actually run AI models
    with patch("main.run_pipeline") as mock_run:
        mock_run.return_value = None
        r2 = client.post(f"/api/books/{book_id}/generate")

    assert r2.status_code == 200
    assert r2.json()["status"] in ("running", "already_running")
