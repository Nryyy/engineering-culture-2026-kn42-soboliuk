from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_only_and_combines_with_status():
    storage.clear()
    first = client.post("/items", json={"title": "Лекційна ЗАЛА"}).json()
    second = client.post("/items", json={"title": "Мала зала"}).json()
    client.post("/items", json={"title": "Аудиторія", "description": "Зала"})
    assert client.patch(f"/items/{second['id']}", json={"status": "done"}).status_code == 200

    matches = client.get("/items", params={"q": "ЗаЛа"}).json()
    assert [item["id"] for item in matches] == [first["id"], second["id"]]
    assert client.get("/items", params={"q": "зала", "status": "new"}).json() == [first]
    assert client.get("/items?q=").json() == client.get("/items").json()
