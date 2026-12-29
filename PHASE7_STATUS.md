# StudyOS Phase 7 Status

## Implemented

- **MLflow tracking (`mlruns/mlflow.db`, gitignored):**
  - `src/rag/tracked_chain.py`: wraps `src.rag.chain.ask()` to log `provider`, `k`, `chunk_size`, `chunk_overlap`, `embedding_model`, `answer_chars`, `question_tokens_approx`, `latency_s`, `question` tag, and `answer.md` artifact to experiment `studyos-rag`.
  - `src/rag/eval_sweep.py`: CLI-configurable RAG sweep (local Ollama default; supports `--providers`, `--ks`, `--limit`) plus `--log-existing` to log `experiments/rag_eval.csv` without calling an LLM.
  - `src/model/log_finetune_mlflow.py`: replays the completed Phase 6 Kaggle T4 LoRA training/eval curves (`training_log.json`, `training_metrics.json`, `adapter_config.json`, `lora_loss_curve.png`, `finetune_vs_rag.csv`) into experiment `studyos-finetune` and registers `studyos-llm` in the MLflow Model Registry via `MlflowClient.create_model_version` (compatible with MLflow 3.x).
- **FastAPI service (`src/api/main.py`):**
  - `GET /health` → `{"status": "ok", "service": "studyos"}`
  - `POST /ask` → validates `question` (3–500 chars), `provider` (`ollama` default), `k` (1–10), `show_sources`; delegates to `src.rag.chain.ask`.
  - `POST /studyplan` → validates `topic` (3–200 chars), `provider`; delegates to `src.agents.study_crew.generate_study_material` (returns `study_plan`, `quiz`, `research`).
- **pytest suite:**
  - `tests/test_chunking.py`: chunk count, unique IDs, metadata preservation, parameter validation.
  - `tests/test_retriever.py`: `@pytest.mark.integration` ChromaDB similarity search test.
  - `tests/test_api.py`: `/health`, Pydantic 422 validation, and mocked `/ask` + `/studyplan` endpoints.
  - `tests/test_tracked_chain.py`: verifies MLflow logs params, metrics, tag, and `answer.md` to a temporary SQLite store.
- **Tooling & CI:**
  - `pyproject.toml`: `ruff` (`E`, `F`, `I`, `UP`, line length 100), `black` (line length 100), and `pytest` markers config.
  - `.github/workflows/ci.yml`: runs `ruff`, `black --check`, and unit `pytest` on push/PR to `main`; includes a guarded `docker-build` job that activates once `docker/Dockerfile` is added in Phase 8.
  - `requirements.txt`: added pinned direct MLOps dependencies (`mlflow`, `fastapi`, `uvicorn`, `pytest`, `httpx`, `ruff`, `black`).

## Verification completed

- **`pytest` unit suite:** `pytest tests/ -v -m "not integration" --ignore=tests/test_crewai.py` → **19 passed, 1 deselected** (`11.52s`).
- **`pytest` retriever integration test:** `pytest tests/test_retriever.py -v` → **1 passed** (`33.05s`, live local ChromaDB).
- **`ruff` & `black` (Phase 7 files):** **All checks passed; 9 files would be left unchanged.**
  - Note: older pre-Phase-7 modules still report 21 minor lint findings (`16 E501`, `3 I001`, `2 E731`); kept untouched to avoid unrelated churn.
- **FastAPI live smoke check (`uvicorn src.api.main:app --port 8000`):**
  - `GET /health` → `{"status":"ok","service":"studyos"}`
  - `GET /docs` → HTTP `200`
  - OpenAPI paths → `/health`, `/ask`, `/studyplan`
- **MLflow tracking & registry (`sqlite:///mlruns/mlflow.db`):**
  - `studyos-rag`: run `baseline_ollama_k4` (`2b5457f0`) logged with `n_questions`, `avg_answer_chars`, `keyword_hit_count`, `keyword_hit_rate`, and `rag_eval.csv`.
  - `studyos-finetune`: run `qwen2.5-0.5b-lora-r8` (`5e9fa83c`) logged with step-by-step `loss`, `eval_loss`, `mean_token_accuracy`, `eval_mean_token_accuracy`, plots, and adapter metadata.
  - Registered model: **`studyos-llm` version 1**.

## Remaining / optional

- Start the UI anytime with: `mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlruns/mlflow.db --default-artifact-root ./mlruns`.
- Push to GitHub to trigger `.github/workflows/ci.yml` on `main`.
- Optional: run a multi-`k` Ollama sweep (`python -m src.rag.eval_sweep --providers ollama --ks 2 4 6 --limit 5`) once Ollama is running to compare additional RAG runs in MLflow.
