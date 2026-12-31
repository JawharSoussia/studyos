"""StudyOS FastAPI service — RAG answers and CrewAI study plans over HTTP."""

from __future__ import annotations

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.rag.llm_factory import DEFAULT_PROVIDER, Provider

load_dotenv()

app = FastAPI(title="StudyOS API", version="0.1.0")


def _generate_study_material(topic: str, provider: Provider) -> dict[str, str]:
    from src.agents.study_crew import generate_study_material

    return generate_study_material(topic, provider=provider)


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)
    provider: Provider = DEFAULT_PROVIDER
    k: int = Field(4, ge=1, le=10)
    show_sources: bool = True


class StudyPlanRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=200)
    provider: Provider = DEFAULT_PROVIDER


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check for local development, tests, and Docker HEALTHCHECK."""
    return {"status": "ok", "service": "studyos"}


@app.post("/ask")
def ask_endpoint(req: AskRequest) -> dict[str, object]:
    """Answer a course question using the Phase 2 RAG pipeline."""
    try:
        from src.rag.chain import ask as rag_ask

        answer = rag_ask(
            req.question,
            provider=req.provider,
            k=req.k,
            show_sources=req.show_sources,
        )
        return {
            "question": req.question,
            "answer": answer,
            "provider": req.provider,
            "k": req.k,
        }
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/studyplan")
def studyplan_endpoint(req: StudyPlanRequest) -> dict[str, object]:
    """Generate a study plan and quiz using the Phase 4 CrewAI team."""
    try:
        result = _generate_study_material(req.topic, provider=req.provider)
        return {
            "topic": req.topic,
            "provider": result.get("provider", req.provider),
            "study_plan": result["study_plan"],
            "quiz": result["quiz"],
            "research": result["research"],
        }
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
