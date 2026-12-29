"""Run configurable RAG evaluation sweeps and log summaries to MLflow."""

from __future__ import annotations

import argparse
from pathlib import Path

import mlflow
import pandas as pd

from src.rag.chunking import CHUNK_SIZE
from src.rag.embeddings import MODEL_NAME as EMBEDDING_MODEL
from src.rag.llm_factory import DEFAULT_PROVIDER, PROVIDERS, Provider
from src.rag.tracked_chain import MLFLOW_EXPERIMENT, configure_mlflow, tracked_ask

ROOT = Path(__file__).resolve().parents[2]
QUESTIONS_PATH = ROOT / "experiments/test_questions.csv"
EXPERIMENTS_DIR = ROOT / "experiments"


def log_existing_eval(
    eval_csv: Path = EXPERIMENTS_DIR / "rag_eval.csv",
    provider: str = DEFAULT_PROVIDER,
    k: int = 4,
    tracking_uri: str | None = None,
) -> str:
    """Log an existing Phase 2 rag_eval.csv summary into MLflow without calling an LLM."""
    if not eval_csv.is_file():
        raise FileNotFoundError(f"Evaluation CSV not found: {eval_csv}")
    df = pd.read_csv(eval_csv)
    configure_mlflow(tracking_uri)
    mlflow.set_experiment(MLFLOW_EXPERIMENT)
    with mlflow.start_run(run_name=f"baseline_{provider}_k{k}") as run:
        mlflow.log_params(
            {
                "provider": provider,
                "k": k,
                "chunk_size": CHUNK_SIZE,
                "embedding_model": EMBEDDING_MODEL,
                "source_csv": eval_csv.name,
            }
        )
        metrics: dict[str, float] = {
            "n_questions": float(len(df)),
        }
        if "answer" in df.columns:
            metrics["avg_answer_chars"] = float(
                df["answer"].fillna("").astype(str).str.len().mean()
            )
        if "keyword_hit" in df.columns:
            hits = df["keyword_hit"].astype(bool)
            metrics["keyword_hit_count"] = float(hits.sum())
            metrics["keyword_hit_rate"] = float(hits.mean())
        mlflow.log_metrics(metrics)
        mlflow.log_artifact(str(eval_csv))
        return run.info.run_id


def run_sweep(
    providers: list[Provider],
    ks: list[int],
    limit: int | None = None,
    questions_path: Path = QUESTIONS_PATH,
    tracking_uri: str | None = None,
) -> list[dict]:
    """Evaluate provider/k combinations and log per-question and summary runs."""
    df_q = pd.read_csv(questions_path)
    questions = df_q["question"].tolist()
    if limit is not None:
        questions = questions[:limit]

    configure_mlflow(tracking_uri)
    mlflow.set_experiment(MLFLOW_EXPERIMENT)
    summaries: list[dict] = []

    for provider in providers:
        for k in ks:
            rows = []
            for question in questions:
                answer = tracked_ask(
                    question,
                    provider=provider,
                    k=k,
                    tracking_uri=tracking_uri,
                    show_sources=False,
                )
                rows.append(
                    {
                        "question": question,
                        "answer": answer,
                        "provider": provider,
                        "k": k,
                        "answer_chars": len(answer),
                    }
                )
            out_csv = EXPERIMENTS_DIR / f"eval_{provider}_k{k}.csv"
            pd.DataFrame(rows).to_csv(out_csv, index=False, encoding="utf-8")
            avg_chars = sum(r["answer_chars"] for r in rows) / max(len(rows), 1)
            with mlflow.start_run(run_name=f"{provider}_k{k}_summary"):
                mlflow.log_params(
                    {
                        "provider": provider,
                        "k": k,
                        "chunk_size": CHUNK_SIZE,
                        "embedding_model": EMBEDDING_MODEL,
                    }
                )
                mlflow.log_metrics(
                    {
                        "avg_answer_chars": round(avg_chars, 2),
                        "n_questions": float(len(rows)),
                    }
                )
                mlflow.log_artifact(str(out_csv))
            summaries.append(
                {
                    "provider": provider,
                    "k": k,
                    "n_questions": len(rows),
                    "avg_answer_chars": round(avg_chars, 2),
                    "csv": str(out_csv),
                }
            )
    return summaries


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--log-existing",
        action="store_true",
        help="log experiments/rag_eval.csv into MLflow without making LLM calls",
    )
    parser.add_argument(
        "--providers",
        nargs="+",
        choices=PROVIDERS,
        default=[DEFAULT_PROVIDER],
    )
    parser.add_argument("--ks", nargs="+", type=int, default=[2, 4])
    parser.add_argument(
        "--limit", type=int, default=None, help="limit question count for smoke run"
    )
    args = parser.parse_args()

    if args.log_existing:
        run_id = log_existing_eval(provider=args.providers[0])
        print(f"Logged baseline evaluation run: {run_id}")
        return
    summaries = run_sweep(providers=args.providers, ks=args.ks, limit=args.limit)
    for item in summaries:
        print(item)


if __name__ == "__main__":
    main()
