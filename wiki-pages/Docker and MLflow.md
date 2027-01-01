# Docker and MLflow

The Compose stack runs the FastAPI application and MLflow tracking server.
Course data and MLflow data are mounted from the host so they persist across
container restarts.

## Requirements and preparation

- Docker Desktop or Docker Engine with the Compose plugin
- `.env` created from `.env.example`
- `data/processed/documents.parquet` for the course corpus
- A running Ollama server on the host, or an optional hosted provider key

The API container builds a Chroma index from the processed Parquet file on
first startup if no index exists. PDFs and generated indexes remain local and
are not included in the image.

## Start the stack

Run from the project root:

```powershell
Copy-Item .env.example .env
docker compose -f docker/docker-compose.yml up --build -d
docker compose -f docker/docker-compose.yml ps
```

The API container reaches host Ollama at `host.docker.internal:11434`. Ensure
the configured Ollama model is available on the host.

## Services

| Service | Host URL | Purpose |
|---|---|---|
| FastAPI | <http://localhost:8000/docs> | API and OpenAPI UI |
| Health | <http://localhost:8000/health> | API liveness |
| MLflow | <http://localhost:5000> | Tracking UI |

The Streamlit UI is not part of the Compose stack; run it locally with
`streamlit run src/api/app.py`.

## Logs and shutdown

```powershell
docker compose -f docker/docker-compose.yml logs -f app mlflow
docker compose -f docker/docker-compose.yml down
```

`down` stops and removes containers and the Compose network while preserving
the mounted host data. Do not remove `data/` or `mlruns/` if you need to keep
the index and tracking runs.

## MLflow runs

The project includes tracking for RAG runs and fine-tuning experiments. In
Compose, MLflow uses port 5000 and persistent storage under the host `mlruns/`
directory. The `MLFLOW_TRACKING_URI` inside the application container points
to the Compose MLflow service.

For local MLflow usage, see the scripts in `src/rag/` and `src/model/`.
