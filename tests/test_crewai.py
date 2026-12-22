from __future__ import annotations

import asyncio
import os
import unittest
from unittest.mock import patch

from langchain_core.documents import Document

from src.agents.crew_agents import (
    DEFAULT_OLLAMA_MAX_TOKENS,
    DEFAULT_OLLAMA_TIMEOUT_SECONDS,
    crew_llm,
)
from src.agents.study_crew import _run_crew_kickoff, validate_quiz
from src.agents.tools import SearchNotesTool


def make_quiz() -> str:
    lines = ["# Quiz"]
    for question_number in range(1, 11):
        lines.extend(
            [
                f"{question_number}. Question {question_number}?",
                "A. First option",
                "B. Second option",
                "C. Third option",
                "D. Fourth option",
            ]
        )
    lines.append("## Answer Key")
    lines.extend(
        f"{question_number}. B — Explanation [S1]"
        for question_number in range(1, 11)
    )
    return "\n".join(lines)


class FakeRetriever:
    def invoke(self, query: str) -> list[Document]:
        self.query = query
        return [
            Document(
                page_content="Factory Method delegates object creation.",
                metadata={"source_file": "patterns.pdf", "page_number": 12},
            )
        ]


class FakeVectorStore:
    def __init__(self) -> None:
        self.retriever = FakeRetriever()

    def as_retriever(self, search_kwargs):
        self.search_kwargs = search_kwargs
        return self.retriever


class CrewAIPhaseTests(unittest.TestCase):
    def test_quiz_requires_ten_four_option_questions_and_cited_key(self) -> None:
        quiz = make_quiz()
        validate_quiz(quiz)

        missing_last_question = quiz.replace(
            "10. Question 10?\n"
            "A. First option\n"
            "B. Second option\n"
            "C. Third option\n"
            "D. Fourth option\n",
            "",
        )
        with self.assertRaisesRegex(ValueError, "exactly 10"):
            validate_quiz(missing_last_question)
        with self.assertRaisesRegex(ValueError, "four options"):
            validate_quiz(quiz.replace("D. Fourth option\n", "", 1))
        with self.assertRaisesRegex(ValueError, "citation"):
            validate_quiz(quiz.replace("[S1]", "", 1))

        unbracketed_citation_quiz = quiz.replace("[S1]", "S1: patterns.pdf, p.12")
        validate_quiz(unbracketed_citation_quiz)

    def test_search_tool_returns_passage_with_filename_and_page(self) -> None:
        vectorstore = FakeVectorStore()
        with patch(
            "src.agents.tools.load_vectorstore",
            return_value=vectorstore,
        ):
            tool = SearchNotesTool()
            result = tool.run(query="Factory Method")

        self.assertIn("[S1] patterns.pdf, p.12", result)
        self.assertIn("delegates object creation", result)
        self.assertEqual(vectorstore.retriever.query, "Factory Method")
        self.assertEqual(vectorstore.search_kwargs, {"k": 4})

    def test_ollama_crew_llm_applies_timeout_and_token_budget(self) -> None:
        with patch.dict(
            os.environ,
            {
                "OLLAMA_MODEL": "qwen3:4b-instruct-2507-q4_K_M",
                "OLLAMA_TIMEOUT": "180",
                "OLLAMA_MAX_TOKENS": "2048",
                "OLLAMA_CONTEXT_WINDOW": "4096",
            },
            clear=False,
        ):
            llm = crew_llm("ollama")

        self.assertEqual(llm.model, "qwen3:4b-instruct-2507-q4_K_M")
        self.assertEqual(llm.timeout, 180.0)
        self.assertEqual(llm.max_tokens, 2048)
        self.assertEqual(llm.context_window_size, 4096)

        with patch.dict(
            os.environ,
            {"OLLAMA_TIMEOUT": "0"},
            clear=False,
        ):
            with self.assertRaisesRegex(ValueError, "OLLAMA_TIMEOUT"):
                crew_llm("ollama")

        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("OLLAMA_TIMEOUT", None)
            os.environ.pop("OLLAMA_MAX_TOKENS", None)
            default_llm = crew_llm("ollama")
        self.assertEqual(default_llm.timeout, DEFAULT_OLLAMA_TIMEOUT_SECONDS)
        self.assertEqual(default_llm.max_tokens, DEFAULT_OLLAMA_MAX_TOKENS)

    def test_run_crew_kickoff_works_inside_running_event_loop(self) -> None:
        class FakeCrew:
            def kickoff(self, inputs: dict[str, str]) -> str:
                try:
                    asyncio.get_running_loop()
                except RuntimeError:
                    return f"ok:{inputs['topic']}"
                raise RuntimeError("called on running event loop")

        async def call_from_loop() -> str:
            return _run_crew_kickoff(FakeCrew(), {"topic": "Factory Method"})

        self.assertEqual(asyncio.run(call_from_loop()), "ok:Factory Method")


if __name__ == "__main__":
    unittest.main()
