# Quickstart

This guide starts StudyOS locally on Windows. The project CI uses Python 3.11.
The first run also downloads the multilingual embedding model, so indexing can
take a while.

## Requirements

- Python 3.11
- Git
- Ollama with a configured model, or credentials for an optional hosted provider
- Course PDFs that you are authorized to use

## Install and prepare the course index

Run commands from the project root, the directory containing `requirements.txt`
and `src/`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Place PDF files directly in `data/raw/`. Then extract page text and build the
vector index:

```powershell
python -m src.ingestion.load
python -m src.rag.vectorstore
```

The ingestion step writes `data/processed/documents.parquet`; the vector-store
step writes the Chroma index under `data/chroma/`. These data directories are
local and are not part of the source repository.

## Start Ollama

Install and start Ollama, then pull the configured default model:

```powershell
ollama pull qwen3:4b
```

The default `.env.example` points the API to `http://localhost:11434/v1` and
selects `qwen3:4b`.

## Run the API and UI

Open two terminals from the project root and activate `.venv` in each.

Terminal 1:

```powershell
uvicorn src.api.main:app --host 127.0.0.1 --port 8000
```

Terminal 2:

```powershell
streamlit run src/api/app.py
```

Open <http://localhost:8501>. The API documentation is at
<http://localhost:8000/docs>. Use the Chat tab to ask a course question or the
Study Plan & Quiz tab to generate learning materials for a topic.

To stop each service, press `Ctrl+C` in its terminal.

## Linux and macOS activation

The virtual-environment activation command for Bash is:

```bash
source .venv/bin/activate
```

The remaining Python and service commands are the same.

## Docker alternative

For Docker setup, including Ollama connectivity from a container, see
[[Docker and MLflow]].
