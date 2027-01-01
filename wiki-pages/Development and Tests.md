# Development and Tests

## Repository layout

```text
src/
  api/          FastAPI and Streamlit
  ingestion/    PDF text extraction and dataset creation
  rag/          Chunking, embeddings, retrieval, providers, MLflow
  agents/       CrewAI, LangGraph, and AutoGen
  model/        PyTorch and fine-tuning workflows
tests/          Unit and integration tests
docker/         Dockerfiles, Compose, and entrypoint
docs/           Architecture documentation and UI screenshots
experiments/    Evaluation and training artifacts
```

## Environment setup

Create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Do not commit `.env`, local course data, vector indexes, MLflow runs, or large
generated model files.

## Tests

Run the API tests:

```powershell
python -m pytest tests/test_api.py -v
```

Run the unit test selection used by CI:

```powershell
python -m pytest tests/ -v -m "not integration" `
  --ignore=tests/test_crewai.py --ignore=tests/test_autogen_debate.py
```

The retriever integration test requires a prepared local vector store:

```powershell
python -m pytest tests/test_retriever.py -v
```

## Lint and format

```powershell
python -m ruff check src/api src/rag/tracked_chain.py src/rag/eval_sweep.py `
  src/model/log_finetune_mlflow.py tests/test_api.py tests/test_chunking.py `
  tests/test_retriever.py tests/test_tracked_chain.py

python -m black --check src/api src/rag/tracked_chain.py src/rag/eval_sweep.py `
  src/model/log_finetune_mlflow.py tests/test_api.py tests/test_chunking.py `
  tests/test_retriever.py tests/test_tracked_chain.py
```

CI runs on pushes and pull requests targeting `main`. It runs Ruff, Black, and
unit tests.

## Making changes

- Keep changes focused and follow existing code patterns.
- Add tests for new behavior and bug fixes.
- Never use real API keys in tests, docs, or screenshots.
- Keep test data synthetic or authorized for publication.
- Check `git status` before committing to avoid adding local data and outputs.
