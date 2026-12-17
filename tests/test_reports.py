import csv
import io

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    titles = ['Зала "А", 101', "Друга"]
    for title in titles:
        assert client.post("/items", json={"title": title}).status_code == 201

    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert [row["title"] for row in rows] == titles
    assert (tmp_path / "exports" / "items.csv").read_bytes() == response.content


def test_export_rejects_outside_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    outside = tmp_path / "outside.csv"
    for name in ("../outside.csv", r"..\outside.csv", str(outside)):
        response = client.get("/reports/export.csv", params={"filename": name})
        assert not outside.exists()
        assert response.status_code == 422
