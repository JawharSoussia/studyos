# LEARNINGS.md — StudyOS

| Term | What I built | Key problem I solved |
|---|---|---|
| Python | Python 3.11 application, scripts, and tests | Virtual environments, module execution, and direct dependency pinning |
| LLM | Ollama default plus Groq, OpenAI, and Mistral provider factory | Provider-specific configuration and request error isolation |
| OpenAI | Optional ChatOpenAI provider configuration | API-key handling and hosted-provider selection |
| Mistral AI | Optional Mistral provider and LangChain integration | Selecting a hosted provider without making it the default |
| Hugging Face | Multilingual course embeddings and fine-tuning experiments | Keeping embeddings local while separating remote LLM calls |
| RAG | Chroma retrieval and cited course answers | Chunk metadata, retrieval limits, and source grounding |
| LangChain | Splitters, embeddings, retrievers, and provider chains | Composing retrieval, prompts, and LLM output |
| LangGraph | Critique/regenerate workflow and retry state | Conditional edges and bounded retry behavior |
| CrewAI | Researcher, teacher, and quiz-maker study material team | Retriever tool wrapping and task context chaining |
| AutoGen | Answerer/Critic debate with a message cap | Termination conditions and critique transcript review |
| PyTorch | Scratch classifier and LoRA fine-tuning experiments | Device handling and training/evaluation loops |
| MLOps | MLflow tracking/registry, pytest, and GitHub Actions | Comparable RAG sweeps and integration-test isolation |
| Docker | Multi-stage API image and Compose stack | Persistent Chroma and MLflow data, cache volumes, and .env separation |
| Streamlit | Chat front end against the FastAPI `/ask` endpoint | Provider/k controls and clear API error feedback |
