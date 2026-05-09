from fastapi.testclient import TestClient

from latex_editor.main import app


client = TestClient(app)


def test_health_reports_local_tools():
    response = client.get("/api/health")

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert isinstance(body["codex_available"], bool)
    assert isinstance(body["latex_engines"], list)


def test_compile_rejects_empty_source():
    response = client.post("/api/latex/compile", json={"source": "", "engine": "latexmk"})

    assert response.status_code == 422


def test_codex_assist_rejects_empty_instruction():
    response = client.post(
        "/api/codex/assist",
        json={"source": "\\documentclass{article}", "instruction": ""},
    )

    assert response.status_code == 422
