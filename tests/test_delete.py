from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _create_two():
    storage.clear()
    first = client.post("/items", json={"title": "Ауд. 301"}).json()
    second = client.post("/items", json={"title": "Ауд. 305"}).json()
    return first, second


def test_delete_returns_204_and_removes_booking():
    first, second = _create_two()

    response = client.delete(f"/items/{first['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/items/{first['id']}").status_code == 404
    assert client.get("/items").json() == [second]


def test_repeated_delete_returns_404():
    first, _ = _create_two()
    client.delete(f"/items/{first['id']}")

    assert client.delete(f"/items/{first['id']}").status_code == 404


def test_delete_unknown_booking_returns_404():
    storage.clear()

    assert client.delete("/items/999").status_code == 404
