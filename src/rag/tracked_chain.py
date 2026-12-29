"""RAG chain wrapper that logs parameters, metrics, and outputs to MLflow."""

from __future__ import annotations

import time
from pathlib import Path

import mlflow

from src.rag.chain import ask
from src.rag.chunking import CHUNK_OVERLAP, CHUNK_SIZE
from src.rag.embeddings import MODEL_NAME as EMBEDDING_MODEL
from src.rag.llm_factory import DEFAULT_PROVIDER, Provider

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TRACKING_URI = f"sqlite:///{(ROOT / 'mlruns/mlflow.db').as_posix()}"
MLFLOW_EXPERIMENT = "studyos-rag"


def configure_mlflow(tracking_uri: str | None = None) -> str:
    """Point MLflow at the local SQLite tracking store unless overridden."""
    uri = tracking_uri or DEFAULT_TRACKING_URI
    if uri.startswith("sqlite:///"):
        db_path = Path(uri.removeprefix("sqlite:///"))
        db_path.parent.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(uri)
    return uri


def tracked_ask(
    question: str,
    provider: Provider = DEFAULT_PROVIDER,
    k: int = 4,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
    run_name: str | None = None,
    tracking_uri: str | None = None,
    show_sources: bool = True,
) -> str:
    """Run the RAG chain and log run metadata and diagnostics to MLflow."""
    configure_mlflow(tracking_uri)
    mlflow.set_experiment(MLFLOW_EXPERIMENT)
    with mlflow.start_run(run_name=run_name):
        mlflow.log_params(
            {
                "provider": provider,
                "k": k,
                "chunk_size": chunk_size,
                "chunk_overlap": chunk_overlap,
                "embedding_model": EMBEDDING_MODEL,
            }
        )
        start = time.perf_counter()
        answer = ask(question, provider=provider, k=k, show_sources=show_sources)
        latency_s = time.perf_counter() - start

        mlflow.log_metrics(
            {
                "answer_chars": len(answer),
                "question_tokens_approx": len(question.split()) * 1.3,
                "latency_s": round(latency_s, 3),
            }
        )
        mlflow.set_tag("question", question[:120])
        mlflow.log_text(answer, "answer.md")
        return answer
