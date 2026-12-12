from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_missing_booking_returns_404():
    storage.clear()
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["detail"] == "Запис не знайдено"


def test_empty_title_rejected_without_saving_booking():
    storage.clear()
    response = client.post("/items", json={"title": ""})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "title"]
    assert client.get("/items").json() == []
