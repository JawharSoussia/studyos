# StudyOS

StudyOS provides a FastAPI service for answering questions from course material.
The Docker Compose stack runs the API and a persistent MLflow tracking server.

## Docker quickstart

Requirements: Docker Desktop (or Docker Engine with Compose), and a prepared
course corpus. The first run needs `data/processed/documents.parquet` from the
Phase 2 ingestion workflow; the container builds and persists its Chroma index
at `data/chroma/`. These data directories are intentionally excluded from Git
and from the Docker build context.

1. Create the local environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

   Ollama is the default provider. Install/start Ollama on the host, pull the
   configured model (`ollama pull qwen3:4b`), and make its API reachable from
   Docker at `host.docker.internal:11434`. Alternatively, set credentials for
   a hosted provider in `.env` and specify that provider in the `/ask` request.

2. Start the stack from the repository root:

   ```powershell
   docker compose -f docker/docker-compose.yml up --build -d
   docker compose -f docker/docker-compose.yml ps
   ```

3. Check the API at <http://localhost:8000/docs> and MLflow at
   <http://localhost:5000>. Health endpoint:

   ```powershell
   Invoke-RestMethod http://localhost:8000/health
   ```

   To ask a question using the default Ollama provider:

   ```powershell
   $body = @{ question = "Que fait le pattern Factory Method ?" } | ConvertTo-Json
   Invoke-RestMethod -Uri http://localhost:8000/ask -Method Post `
     -ContentType "application/json" -Body $body
   ```

The Compose file mounts `data/` and `mlruns/` from the host so the vector
index and MLflow database/artifacts survive container restarts. A named volume
caches the downloaded embedding model; the first `/ask` may take several
minutes while that model is downloaded. Follow logs
with `docker compose -f docker/docker-compose.yml logs -f app mlflow`; stop
without deleting persisted data using
`docker compose -f docker/docker-compose.yml down`.

Never commit `.env` or API keys.
