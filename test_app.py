import os

import pytest

pytestmark = pytest.mark.skipif(
    "DATABASE_URL" not in os.environ, reason="DATABASE_URL is not set"
)


@pytest.fixture
def client():
    # Import here: app.py needs DATABASE_URL at import time
    from app import app, get_conn

    with get_conn() as conn:
        conn.execute("TRUNCATE todos RESTART IDENTITY")
    return app.test_client()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_ready(client):
    response = client.get("/ready")
    assert response.status_code == 200


def test_create_and_list_todo(client):
    response = client.post("/todos", json={"title": "learn docker"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "learn docker", "done": False}

    response = client.get("/todos")
    assert [t["title"] for t in response.get_json()] == ["learn docker"]


def test_empty_title_is_rejected(client):
    response = client.post("/todos", json={"title": "  "})
    assert response.status_code == 400


def test_mark_done(client):
    client.post("/todos", json={"title": "write dockerfile"})
    response = client.patch("/todos/1", json={"done": True})
    assert response.status_code == 200
    assert response.get_json()["done"] is True


def test_update_missing_todo_returns_404(client):
    response = client.patch("/todos/999", json={"done": True})
    assert response.status_code == 404


def test_delete_todo(client):
    client.post("/todos", json={"title": "temporary"})
    assert client.delete("/todos/1").status_code == 204
    assert client.get("/todos").get_json() == []
