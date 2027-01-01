# StudyOS

**An AI study companion that answers from local course PDFs with retrieval citations.**

![StudyOS Streamlit chat](docs/studyos-streamlit.png)

![Python 3.11](https://img.shields.io/badge/python-3.11-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Docker](https://img.shields.io/badge/docker-compose-ready-2496ED)

## Features

- Retrieval-augmented answers from a local ChromaDB index
- Page-aware citations from the course PDFs
- Ollama default plus optional Groq, OpenAI, and Mistral providers
- FastAPI endpoints for `/ask` and `/studyplan`
- Streamlit chat UI with provider and retrieval controls
- CrewAI study-plan and quiz generation
- LangGraph critique/regenerate workflow
- AutoGen Answerer/Critic debate
- LoRA fine-tuning experiments and MLflow tracking

## Architecture

See [docs/architecture.md](docs/architecture.md). It includes the application flow and
[LangGraph workflow](experiments/langgraph_workflow.mmd).

```mermaid
flowchart LR
    PDF[Course PDFs] --> ING[pypdf ingestion]
    ING --> CHUNK[LangChain chunking]
    CHUNK --> EMB[Multilingual Hugging Face embeddings]
    EMB --> CHROMA[(ChromaDB)]
    CHROMA --> RAG[RAG chain]
    RAG --> API[FastAPI :8000]
    RAG --> LG[LangGraph critique loop]
    RAG --> CREW[CrewAI study plan]
    LG --> API
    CREW --> API
    API --> UI[Streamlit :8501]
    API --> MLFLOW[MLflow :5000]
    COMPOSE[Docker Compose] -.-> API
    COMPOSE -.-> MLFLOW
```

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

## Manual quickstart

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env

# Terminal 1
uvicorn src.api.main:app --port 8000

# Terminal 2
streamlit run src/api/app.py
```

Open <http://localhost:8501>. Ask a question such as:

> Que fait le pattern Factory Method ?

The API must already have `data/processed/documents.parquet` and a populated
Chroma index. Start Ollama and pull the configured model with
`ollama pull qwen3:4b` for the default local provider.

## Demo

Demo video: not yet published. A verified run should show the Streamlit answer,
citations, study plan and quiz, LangGraph retry trace, and MLflow runs.

## Stack

| Term | Use in StudyOS |
|---|---|
| Python | Application, ingestion, agents, tests, and scripts |
| LLM | Ollama, Groq, OpenAI, and Mistral chat providers |
| OpenAI | Optional hosted provider |
| Mistral AI | Optional hosted provider and LangChain integration |
| Hugging Face | Multilingual embeddings and fine-tuning |
| RAG | Retrieved course context plus cited answers |
| LangChain | Chunking, embeddings, retrieval, and LLM chains |
| LangGraph | Critique and regenerate workflow |
| CrewAI | Researcher-to-teacher study material team |
| AutoGen | Answerer/Critic debate |
| PyTorch | Fine-tuning and from-scratch classifier work |
| MLOps | MLflow tracking, registry, pytest, and GitHub Actions |
| Docker | API and MLflow Compose deployment |
| Streamlit | Interactive chat front end |

## Project structure

```text
src/
  api/           FastAPI and Streamlit
  ingestion/     PDF loading and course dataset preparation
  rag/           chunking, embeddings, retrieval, providers
  agents/        LangGraph, CrewAI, and AutoGen
  model/         PyTorch and LoRA training
tests/           API, RAG, agent, and MLOps tests
docs/            Architecture documentation
docker/          Dockerfiles and Compose configuration
experiments/     evaluation outputs and training artifacts
.github/         CI workflow
```

## Roadmap

The detailed implementation phases are in [../phase-0-setup.md](../phase-0-setup.md)
through [../phase-9-portfolio.md](../phase-9-portfolio.md).

See [LEARNINGS.md](LEARNINGS.md) for implementation and problem-solving notes.
