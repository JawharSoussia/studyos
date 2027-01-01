# Configuration

StudyOS loads local settings from `.env`. Start from `.env.example` and keep
`.env` out of version control.

## Chat providers

The API and Streamlit interface support these providers:

| Provider | Default model | Configuration |
|---|---|---|
| `ollama` | `qwen3:4b` | Local Ollama server; default provider |
| `groq` | `openai/gpt-oss-20b` | `GROQ_API_KEY`, optional `GROQ_MODEL` |
| `openai` | `gpt-4o-mini` | `OPENAI_API_KEY`, optional `OPENAI_MODEL` |
| `mistral` | `mistral-small-latest` | `MISTRAL_API_KEY`, optional `MISTRAL_MODEL` |

OpenAI and Mistral usage may incur charges. Groq quota and limits depend on
the account. Check each provider's current terms before sending requests.

The variables in `.env.example` are:

```dotenv
OLLAMA_MODEL=qwen3:4b
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_CONTEXT_WINDOW=4096
OLLAMA_TIMEOUT=420
OLLAMA_MAX_TOKENS=3072

GROQ_API_KEY=
GROQ_MODEL=openai/gpt-oss-20b

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini

MISTRAL_API_KEY=
MISTRAL_MODEL=mistral-small-latest
```

Leave unused hosted-provider keys blank. Never paste real key values into
documentation, issues, screenshots, or commits.

## Streamlit API URL

The UI reads `STUDYOS_API_URL`, defaulting to `http://localhost:8000`. Set this
when the API is hosted somewhere other than that URL. In Docker Compose, the API
is exposed on host port 8000.

## Course-data paths

The PDF loader reads `data/raw/` by default and writes extracted records to
`data/processed/`. These can be overridden with `RAW_DIR` and `PROCESSED_DIR`.
The Chroma store defaults to `data/chroma/`.

## Provider selection

In the Streamlit sidebar, choose the LLM provider. The selection applies to
both chat and study-material generation. The retrieved-chunks slider (`k`)
applies to chat retrieval; the `/ask` endpoint accepts values from 1 to 10.

For Ollama, the API expects an OpenAI-compatible endpoint at the configured
base URL. CrewAI connects to the Ollama host using the same base URL without
the `/v1` suffix.
