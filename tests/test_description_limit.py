from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_create_description_limit():
    storage.clear()
    payload = {"title": "Тест-А", "description": "я" * 1000}
    created = client.post("/items", json=payload)
    assert created.status_code == 201
    assert created.json()["description"] == payload["description"]

    payload["description"] += "я"
    assert client.post("/items", json=payload).status_code == 422
    assert client.get("/items").json() == [created.json()]


def test_update_description_limit():
    storage.clear()
    item = client.post("/items", json={"title": "Тест-Б"}).json()
    url = f"/items/{item['id']}"
    description = "я" * 1000
    updated = client.patch(url, json={"description": description})
    assert updated.status_code == 200
    assert updated.json()["description"] == description

    assert client.patch(url, json={"description": description + "я"}).status_code == 422
    assert client.get(url).json() == updated.json()
