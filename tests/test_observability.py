import json

from fastapi.testclient import TestClient

from app.main import app, storage


def test_request_logs_and_metrics(monkeypatch, capsys):
    def fail():
        raise RuntimeError("storage unavailable")

    monkeypatch.setattr(storage, "list_all", fail)
    client = TestClient(app, raise_server_exceptions=False)
    before = client.get("/metrics").json()
    responses = [client.get(path) for path in ("/health", "/missing", "/items")]
    after = client.get("/metrics").json()
    assert after["requests_total"] - before["requests_total"] == 4
    assert after["errors_total"] - before["errors_total"] == 1
    assert sum(after["status_codes"].values()) == after["requests_total"]
    assert after["duration_ms_p95"] >= 0
    logs = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert len(logs) == 5
    assert logs[3]["exception"] == "RuntimeError"
    assert "storage unavailable" not in json.dumps(logs)
    assert len({row["request_id"] for row in logs}) == 5
    assert [row["level"] for row in logs[1:-1]] == ["info", "warning", "error"]
    for row, response, status in zip(logs[1:-1], responses, (200, 404, 500), strict=True):
        assert row["status"] == response.status_code == status
        assert row["request_id"] == response.headers["X-Request-ID"]
