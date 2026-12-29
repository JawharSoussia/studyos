"""Unit tests for the StudyOS FastAPI endpoints."""

from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "studyos"}


def test_ask_validation_rejects_short_question() -> None:
    response = client.post("/ask", json={"question": "a"})
    assert response.status_code == 422


def test_ask_validation_rejects_invalid_provider() -> None:
    response = client.post("/ask", json={"question": "Que fait Singleton ?", "provider": "invalid"})
    assert response.status_code == 422


def test_ask_endpoint_returns_mocked_answer() -> None:
    with patch("src.rag.chain.ask", return_value="Une seule instance [S1].") as mocked:
        response = client.post(
            "/ask",
            json={"question": "Que garantit Singleton ?", "provider": "ollama", "k": 3},
        )
    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"] == "Une seule instance [S1]."
    assert payload["provider"] == "ollama"
    assert payload["k"] == 3
    mocked.assert_called_once_with(
        "Que garantit Singleton ?",
        provider="ollama",
        k=3,
        show_sources=True,
    )


def test_studyplan_validation_rejects_short_topic() -> None:
    response = client.post("/studyplan", json={"topic": "hi"})
    assert response.status_code == 422


def test_studyplan_endpoint_returns_mocked_material() -> None:
    fake_result = {
        "research": "Notes [S1]",
        "study_plan": "Plan [S1]",
        "quiz": "Quiz [S1]",
        "provider": "ollama",
    }
    with patch("src.agents.study_crew.generate_study_material", return_value=fake_result):
        response = client.post(
            "/studyplan",
            json={"topic": "Factory Method", "provider": "ollama"},
        )
    assert response.status_code == 200
    payload = response.json()
    assert payload["topic"] == "Factory Method"
    assert payload["study_plan"] == "Plan [S1]"
    assert payload["quiz"] == "Quiz [S1]"
