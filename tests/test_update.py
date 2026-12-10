from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _create(**fields):
    storage.clear()
    payload = {"title": "Ауд. 301, лекція", "description": "30 осіб", **fields}
    return client.post("/items", json=payload).json()


def test_patch_changes_only_given_fields():
    item = _create()

    response = client.patch(f"/items/{item['id']}", json={"status": "done"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "done"
    assert body["title"] == item["title"]
    assert body["description"] == item["description"]
    assert client.get(f"/items/{item['id']}").json()["status"] == "done"


def test_patch_can_change_title_and_description():
    item = _create()

    body = client.patch(
        f"/items/{item['id']}", json={"title": "Ауд. 305", "description": "25 осіб"}
    ).json()

    assert body["title"] == "Ауд. 305"
    assert body["description"] == "25 осіб"
    assert body["status"] == item["status"]


def test_patch_unknown_item_returns_404():
    storage.clear()

    assert client.patch("/items/999", json={"status": "done"}).status_code == 404


def test_patch_invalid_value_returns_422_and_keeps_item():
    item = _create()

    assert client.patch(f"/items/{item['id']}", json={"title": ""}).status_code == 422
    assert client.patch(f"/items/{item['id']}", json={"status": "lost"}).status_code == 422
    assert client.get(f"/items/{item['id']}").json() == item
