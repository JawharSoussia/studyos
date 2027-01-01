## Architecture

The implemented application keeps course PDFs and the vector index local. The
API selects an Ollama, Groq, OpenAI, or Mistral provider at request time.

```mermaid
flowchart LR
    PDF[PDFs / notes] --> ING[Ingestion<br/>pypdf + pandas]
    ING --> PARQ[(documents.parquet)]
    PARQ --> CHUNK[Chunking<br/>LangChain splitter]
    CHUNK --> EMB[Embeddings<br/>paraphrase-multilingual-MiniLM - HF]
    EMB --> CHROMA[(ChromaDB)]
    CHROMA --> RAG[RAG chain<br/>OpenAI / Mistral]
    RAG --> LG[LangGraph<br/>critique + retry loop]
    RAG --> CREW[CrewAI crew<br/>Researcher→Teacher→Quiz]
    RAG --> AG[AutoGen<br/>Answerer vs Critic]
    FT[LoRA fine-tune<br/>PyTorch + PEFT] --> SERV
    RAG --> SERV[FastAPI :8000]
    LG --> SERV
    CREW --> SERV
    SERV --> UI[Streamlit UI]
    SERV --> MLFLOW[(MLflow :5000)]
    DOCKER[Docker Compose] -. orchestrates .-> SERV
    DOCKER -.-> MLFLOW
```

## LangGraph workflow

The exported workflow source is
[experiments/langgraph_workflow.mmd](../experiments/langgraph_workflow.mmd).