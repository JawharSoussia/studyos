from __future__ import annotations

import unittest
from unittest.mock import patch

from langchain_core.documents import Document
from langchain_core.messages import AIMessage

from src.agents.langgraph_workflow import (
    MAX_RETRIES,
    _parse_critique,
    build_workflow,
)


class FakeLLM:
    def __init__(self, responses: list[str]) -> None:
        self.responses = responses
        self.prompts: list[str] = []

    def invoke(self, prompt):
        self.prompts.append(prompt.to_string() if hasattr(prompt, "to_string") else prompt)
        return AIMessage(content=self.responses.pop(0))


class FakeRetriever:
    def __init__(self) -> None:
        self.queries: list[str] = []

    def invoke(self, query: str) -> list[Document]:
        self.queries.append(query)
        return [
            Document(
                page_content="A class should have one responsibility.",
                metadata={"source_file": "notes.pdf", "page_number": 2},
            )
        ]


class FakeVectorStore:
    def __init__(self, retriever: FakeRetriever) -> None:
        self.retriever = retriever

    def as_retriever(self, search_kwargs):
        self.search_kwargs = search_kwargs
        return self.retriever


class LangGraphWorkflowTests(unittest.TestCase):
    def test_critique_requires_an_exact_grounded_verdict(self) -> None:
        self.assertTrue(_parse_critique("VERDICT: GROUNDED\nFEEDBACK: looks good")[0])
        self.assertFalse(
            _parse_critique(
                "VERDICT: NOT_GROUNDED\nFEEDBACK: unsupported"
            )[0]
        )
        self.assertFalse(_parse_critique("The answer is GROUNDED")[0])

    def test_retries_stop_at_configured_limit(self) -> None:
        retriever = FakeRetriever()
        answer_llm = FakeLLM(["Draft [S1]"] * (MAX_RETRIES + 1))
        critic_llm = FakeLLM(
            ["VERDICT: NOT_GROUNDED\nFEEDBACK: add a source"] * MAX_RETRIES
            + ["VERDICT: NOT_GROUNDED\nFEEDBACK: still unsupported"]
        )
        with (
            patch(
                "src.agents.langgraph_workflow.get_llm",
                side_effect=[answer_llm, critic_llm],
            ),
            patch(
                "src.agents.langgraph_workflow.load_vectorstore",
                return_value=FakeVectorStore(retriever),
            ),
        ):
            app = build_workflow()
            state = app.invoke(
                {
                    "question": "What is SRP?",
                    "retries": 0,
                    "grounded": False,
                    "history": [],
                },
                config={"configurable": {"thread_id": "retry-limit"}},
            )

        self.assertEqual(state["retries"], MAX_RETRIES)
        self.assertEqual(len(answer_llm.prompts), MAX_RETRIES + 1)

    def test_inconsistent_abstention_is_rejected_and_regenerated(self) -> None:
        retriever = FakeRetriever()
        answer_llm = FakeLLM(
            [
                "The context does not contain this. Extra claim [S1].",
                "The course notes do not contain this information.",
            ]
        )
        critic_llm = FakeLLM(
            ["VERDICT: GROUNDED\nFEEDBACK: looks good"] * 2
        )
        with (
            patch(
                "src.agents.langgraph_workflow.get_llm",
                side_effect=[answer_llm, critic_llm],
            ),
            patch(
                "src.agents.langgraph_workflow.load_vectorstore",
                return_value=FakeVectorStore(retriever),
            ),
        ):
            app = build_workflow()
            state = app.invoke(
                {
                    "question": "What does this unrelated topic mean?",
                    "retries": 0,
                    "grounded": False,
                    "history": [],
                },
                config={"configurable": {"thread_id": "abstention-check"}},
            )

        self.assertEqual(state["retries"], 1)
        self.assertNotIn("[S1]", state["answer"])

    def test_same_thread_retains_history_for_follow_up(self) -> None:
        retriever = FakeRetriever()
        answer_llm = FakeLLM(["It means one responsibility [S1]."] * 2)
        critic_llm = FakeLLM(
            ["VERDICT: GROUNDED\nFEEDBACK: looks good"] * 2
        )
        with (
            patch(
                "src.agents.langgraph_workflow.get_llm",
                side_effect=[answer_llm, critic_llm],
            ),
            patch(
                "src.agents.langgraph_workflow.load_vectorstore",
                return_value=FakeVectorStore(retriever),
            ),
        ):
            app = build_workflow()
            config = {"configurable": {"thread_id": "memory-test"}}
            for question in ("What is SRP?", "Give an example of that."):
                app.invoke(
                    {
                        "question": question,
                        "retries": 0,
                        "grounded": False,
                        "history": [],
                    },
                    config=config,
                )

        self.assertIn("What is SRP?", retriever.queries[1])
        self.assertIn("one responsibility", answer_llm.prompts[1])


if __name__ == "__main__":
    unittest.main()
