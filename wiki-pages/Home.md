# StudyOS Wiki

StudyOS is a local-first AI study companion for asking questions about course
notes, generating cited study plans, and practicing with a quiz. The application
uses a FastAPI service, a Streamlit interface, a persistent ChromaDB index, and
an interchangeable chat-model provider.

## Start here

- [[Quickstart]]: prepare course PDFs and run the application.
- [[Configuration]]: select a model provider and configure environment values.
- [[Course Data and Citations]]: understand ingestion, retrieval, and source labels.
- [[Architecture]]: follow the request path through the system.
- [[API Reference]]: call the health, question-answering, and study-material endpoints.
- [[Study Plan and Quiz]]: generate grounded study materials.
- [[Docker and MLflow]]: run the container stack and view experiment tracking.
- [[Development and Tests]]: run checks and contribute safely.
- [[Troubleshooting]]: diagnose common setup and runtime issues.
- [[Privacy and Security]]: protect API keys and private course material.
- [[Stack and Learnings]]: map technologies to implemented project work.
- [[Publish this Wiki]]: publish these files in GitHub's Wiki repository.

## Core behavior

- Course PDFs are read locally and indexed in a local ChromaDB store.
- Answers are based on retrieved course passages and include source labels,
  filenames, and page numbers.
- Ollama is the default local LLM provider. Groq, OpenAI, and Mistral are
  optional alternatives.
- The Streamlit UI has a Chat tab and a Study Plan & Quiz tab.
- The study-material workflow uses a CrewAI researcher, teacher, and quiz maker.

The repository README and source code are the authority if implementation
details change. The wiki describes the current project and should be updated
alongside relevant code changes.
