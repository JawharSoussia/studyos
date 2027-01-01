# Architecture

StudyOS separates local course-data preparation, retrieval, model calls, and
user interfaces.

```mermaid
flowchart LR
    PDF[Course PDFs] --> ING[pypdf ingestion]
    ING --> PARQ[(documents.parquet)]
    PARQ --> SPLIT[LangChain chunking]
    SPLIT --> EMB[Multilingual Hugging Face embeddings]
    EMB --> CHROMA[(Persistent ChromaDB)]
    CHROMA --> RAG[RAG answer chain]
    RAG --> API[FastAPI]
    API --> UI[Streamlit]
    RAG --> LG[LangGraph workflow]
    RAG --> CREW[CrewAI study-material team]
    API --> MLFLOW[MLflow tracking]
```

## Data preparation

`src/ingestion/load.py` extracts one text record per readable PDF page and
writes a Parquet dataset. `src/rag/chunking.py` splits pages into overlapping
chunks. `src/rag/embeddings.py` provides multilingual local embeddings, and
`src/rag/vectorstore.py` creates or loads the persistent `studyos` Chroma
collection.

## Question-answering path

1. The user submits a question in Streamlit or sends `POST /ask`.
2. FastAPI validates the request and delegates to `src/rag/chain.py`.
3. Chroma retrieves the nearest chunks from the local course index.
4. The chain formats the retrieved text with source labels and page metadata.
5. The selected chat model answers using retrieved context.
6. The response includes inline source labels and a source list.

Ollama is the default provider. Groq, OpenAI, and Mistral are optional providers
selected through the shared LLM factory.

## Study-material path

`POST /studyplan` delegates to `src/agents/study_crew.py`. A sequential CrewAI
crew consists of:

1. A researcher who searches course notes.
2. A teacher who makes a study plan from the research.
3. A quiz maker who creates a cited multiple-choice quiz.

Quiz structure and answer-key citations are validated before the results are
returned and saved under `outputs/`.

## Other implemented components

- `src/agents/langgraph_workflow.py`: stateful retrieval, generation, critique,
  retry, and memory workflow.
- `src/agents/autogen_debate.py`: Answerer/Critic debate with a message cap.
- `src/rag/tracked_chain.py` and `src/rag/eval_sweep.py`: MLflow-backed RAG
  run tracking and evaluation workflows.
- `src/model/`: PyTorch and PEFT/LoRA experiments.
- `docker/docker-compose.yml`: API and MLflow services.

The components above are not all exposed as interactive routes in the web UI.
See [[API Reference]] for the routes currently exposed by FastAPI.
