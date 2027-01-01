# Stack and Learnings

This page maps the project technologies to their concrete use. "Optional"
means the project has a provider or integration path but it may not be active
in a particular local run.

| Technology | Use in StudyOS |
|---|---|
| Python | API, Streamlit app, ingestion, agents, scripts, and tests |
| LLMs | Ollama default, with optional Groq, OpenAI, and Mistral providers |
| Hugging Face | Multilingual local embeddings and model/fine-tuning workflows |
| RAG | Retrieves course chunks and produces source-labeled answers |
| LangChain | PDF chunking, embeddings, retrieval, and model chains |
| LangGraph | Stateful critique and regenerate workflow |
| CrewAI | Sequential course researcher, teacher, and quiz maker |
| AutoGen | Answerer and Critic debate workflow |
| PyTorch | Fine-tuning and classifier experiments |
| PEFT / LoRA | Parameter-efficient fine-tuning experiments |
| FastAPI | Health check, question-answer, and study-material API |
| Streamlit | Chat and study-material user interface |
| MLflow | RAG run tracking and fine-tuning experiment tracking |
| pytest | API, retrieval, chunking, agent, and tracking tests |
| GitHub Actions | CI checks for linting, formatting, and unit tests |
| Docker Compose | Runs API and MLflow with persistent host data |

## Engineering lessons

- Preserve source filename and page metadata through ingestion, chunking, and
  retrieval so that generated answers can be checked against the PDFs.
- Keep local indexing separate from hosted LLM calls; provider selection
  should not silently change the embedding store.
- Add explicit bounds to generated output and retry workflows. For example,
  quiz generation validates ten questions and cited answer-key entries.
- Make local paths and credentials configurable, while keeping secrets and
  course material out of version control.
- Treat generated answers as reviewable suggestions, not as substitutes for
  inspecting their cited source pages.

For implementation details, see [[Architecture]], [[Course Data and Citations]],
and [[Study Plan and Quiz]].
