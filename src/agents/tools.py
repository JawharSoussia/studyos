"""Expose the local course-note vector store to CrewAI agents."""

from __future__ import annotations

import os

from pydantic import BaseModel, Field, PrivateAttr

os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")

from crewai.tools import BaseTool
from langchain_core.retrievers import BaseRetriever

from src.rag.chain import format_docs
from src.rag.vectorstore import load_vectorstore


class SearchNotesInput(BaseModel):
    """Arguments accepted by the course-note search tool."""

    query: str = Field(description="A course topic or question to search for.")


class SearchNotesTool(BaseTool):
    """Retrieve cited passages from the student's local course PDFs."""

    name: str = "search_notes"
    description: str = (
        "Search the student's course PDFs and notes. Returns relevant passages "
        "with source labels, filenames, and page numbers. Use this before making "
        "factual claims about course material."
    )
    args_schema: type[BaseModel] = SearchNotesInput

    _retriever: BaseRetriever | None = PrivateAttr(default=None)

    def _run(self, query: str) -> str:
        if not query.strip():
            raise ValueError("Search query must not be empty.")

        if self._retriever is None:
            self._retriever = load_vectorstore().as_retriever(
                search_kwargs={"k": 4}
            )
        documents = self._retriever.invoke(query)
        if not documents:
            return "No relevant course notes were found."
        return format_docs(documents)


def build_search_notes_tool() -> SearchNotesTool:
    """Create one lazy-loading search tool for a crew run."""
    return SearchNotesTool()
