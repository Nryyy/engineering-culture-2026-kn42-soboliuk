from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_filter_and_sort_work_together():
    storage.clear()
    client.post("/items", json={"title": "Ауд. 301", "status": "done"})
    client.post("/items", json={"title": "Ауд. 302", "status": "new"})
    client.post("/items", json={"title": "Ауд. 303", "status": "done"})

    response = client.get("/items?status=done&sort=-created_at")

    assert [item["title"] for item in response.json()] == ["Ауд. 303", "Ауд. 301"]


def test_unknown_sort_is_rejected_even_with_filter():
    storage.clear()

    assert client.get("/items?status=done&sort=title").status_code == 422


def test_unknown_status_is_rejected_with_explanation():
    storage.clear()

    response = client.get("/items?status=lost")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "status"]
