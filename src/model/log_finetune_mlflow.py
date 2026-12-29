"""Log the Phase 6 LoRA fine-tuning run and artifacts into MLflow."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import mlflow
from mlflow.exceptions import RestException
from mlflow.tracking import MlflowClient

from src.rag.tracked_chain import configure_mlflow

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ADAPTER_DIR = ROOT / "experiments/lora-studyos"
DEFAULT_LOSS_PLOT = ROOT / "experiments/lora_loss_curve.png"
DEFAULT_EVAL_CSV = ROOT / "experiments/finetune_vs_rag.csv"
MLFLOW_EXPERIMENT = "studyos-finetune"
REGISTERED_MODEL_NAME = "studyos-llm"


def log_finetune_run(
    adapter_dir: Path = DEFAULT_ADAPTER_DIR,
    loss_plot: Path = DEFAULT_LOSS_PLOT,
    eval_csv: Path = DEFAULT_EVAL_CSV,
    register: bool = True,
    tracking_uri: str | None = None,
) -> tuple[str, str | None]:
    """Log Phase 6 LoRA training metrics, curves, and adapter metadata to MLflow."""
    metrics_path = adapter_dir / "training_metrics.json"
    log_path = adapter_dir / "training_log.json"
    config_path = adapter_dir / "adapter_config.json"

    if not metrics_path.is_file():
        raise FileNotFoundError(f"Training metrics not found: {metrics_path}")

    summary = json.loads(metrics_path.read_text(encoding="utf-8"))
    configure_mlflow(tracking_uri)
    mlflow.set_experiment(MLFLOW_EXPERIMENT)

    run_name = f"qwen2.5-0.5b-lora-r{summary.get('lora_rank', 8)}"
    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_params(
            {
                "base_model": summary.get("base_model", ""),
                "train_examples": summary.get("train_examples", 0),
                "eval_examples": summary.get("eval_examples", 0),
                "epochs": summary.get("epochs", 0),
                "learning_rate": summary.get("learning_rate", 0),
                "lora_rank": summary.get("lora_rank", 0),
                "dtype": summary.get("dtype", ""),
                "device": summary.get("device", ""),
            }
        )

        # Replay step-by-step loss curve into MLflow charts.
        if log_path.is_file():
            history = json.loads(log_path.read_text(encoding="utf-8"))
            for entry in history:
                step = entry.get("step")
                if step is None:
                    continue
                for key in ("loss", "eval_loss", "mean_token_accuracy", "eval_mean_token_accuracy"):
                    value = entry.get(key)
                    if isinstance(value, (int, float)):
                        mlflow.log_metric(key, float(value), step=int(step))

        for section_name, prefix in (("train_metrics", "final_"), ("eval_metrics", "final_")):
            section = summary.get(section_name, {})
            for key, value in section.items():
                if isinstance(value, (int, float)):
                    mlflow.log_metric(f"{prefix}{key}", float(value))

        # Log lightweight adapter metadata and plots as artifacts under lora-studyos/.
        mlflow.log_artifact(str(metrics_path), artifact_path="lora-studyos")
        if config_path.is_file():
            mlflow.log_artifact(str(config_path), artifact_path="lora-studyos")
        if log_path.is_file():
            mlflow.log_artifact(str(log_path), artifact_path="lora-studyos")
        if loss_plot.is_file():
            mlflow.log_artifact(str(loss_plot), artifact_path="plots")
        if eval_csv.is_file():
            mlflow.log_artifact(str(eval_csv), artifact_path="eval")

        run_id = run.info.run_id
        artifact_uri = run.info.artifact_uri

    model_version: str | None = None
    if register:
        client = MlflowClient()
        try:
            client.get_registered_model(REGISTERED_MODEL_NAME)
        except RestException:
            client.create_registered_model(REGISTERED_MODEL_NAME)
        version = client.create_model_version(
            name=REGISTERED_MODEL_NAME,
            source=f"{artifact_uri.rstrip('/')}/lora-studyos",
            run_id=run_id,
            description="Phase 6 Qwen2.5-0.5B-Instruct LoRA adapter (r=8, Kaggle Tesla T4).",
        )
        model_version = str(version.version)
    return run_id, model_version


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter-dir", type=Path, default=DEFAULT_ADAPTER_DIR)
    parser.add_argument("--no-register", action="store_true")
    args = parser.parse_args()
    run_id, version = log_finetune_run(
        adapter_dir=args.adapter_dir,
        register=not args.no_register,
    )
    print(f"Logged run_id={run_id} to experiment '{MLFLOW_EXPERIMENT}'")
    if version is not None:
        print(f"Registered model '{REGISTERED_MODEL_NAME}' version {version}")


if __name__ == "__main__":
    main()
