"""Unit test for MLflow logging in src.rag.tracked_chain."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from mlflow.tracking import MlflowClient

from src.rag.tracked_chain import MLFLOW_EXPERIMENT, tracked_ask


def test_tracked_ask_logs_params_metrics_and_artifact(tmp_path: Path) -> None:
    db_path = tmp_path / "mlflow.db"
    tracking_uri = f"sqlite:///{db_path.as_posix()}"

    with patch("src.rag.tracked_chain.ask", return_value="Une seule instance [S1]."):
        answer = tracked_ask(
            "Que garantit Singleton ?",
            provider="ollama",
            k=2,
            run_name="unit-test-run",
            tracking_uri=tracking_uri,
        )

    assert answer == "Une seule instance [S1]."
    client = MlflowClient(tracking_uri=tracking_uri)
    experiment = client.get_experiment_by_name(MLFLOW_EXPERIMENT)
    assert experiment is not None
    runs = client.search_runs([experiment.experiment_id])
    assert len(runs) == 1
    run = runs[0]
    assert run.data.params["provider"] == "ollama"
    assert run.data.params["k"] == "2"
    assert run.data.metrics["answer_chars"] == float(len(answer))
    assert "latency_s" in run.data.metrics
    assert run.data.tags["question"] == "Que garantit Singleton ?"
    artifacts = [a.path for a in client.list_artifacts(run.info.run_id)]
    assert "answer.md" in artifacts
