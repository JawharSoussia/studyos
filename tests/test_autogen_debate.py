from __future__ import annotations

import asyncio
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from autogen_core.models import (
    CreateResult,
    ModelCapabilities,
    ModelInfo,
    RequestUsage,
)

from src.agents.autogen_config import build_model_client
from src.agents.autogen_debate import build_debate, run_debate


class ScriptedModelClient:
    """Minimal AutoGen-compatible chat client that returns scripted responses."""

    def __init__(self, replies: list[str]) -> None:
        self._replies = list(replies)
        self.calls = 0

    @property
    def model_info(self) -> ModelInfo:
        return {
            "vision": False,
            "function_calling": True,
            "json_output": True,
            "family": "unknown",
            "structured_output": False,
        }

    @property
    def capabilities(self) -> ModelCapabilities:
        return self.model_info  # type: ignore[return-value]

    async def create(self, messages, **kwargs) -> CreateResult:
        content = self._replies[self.calls]
        self.calls += 1
        return CreateResult(
            finish_reason="stop",
            content=content,
            usage=RequestUsage(prompt_tokens=10, completion_tokens=10),
            cached=False,
        )

    async def close(self) -> None:
        pass


class AutoGenPhaseTests(unittest.TestCase):
    def test_build_model_client_defaults_to_ollama_and_validates_keys(self) -> None:
        with patch.dict(
            os.environ,
            {
                "OLLAMA_MODEL": "qwen3:4b-instruct-2507-q4_K_M",
                "OLLAMA_TIMEOUT": "150",
                "OLLAMA_MAX_TOKENS": "1024",
            },
            clear=False,
        ):
            client = build_model_client("ollama")
            self.assertEqual(client._create_args["model"], "qwen3:4b-instruct-2507-q4_K_M")
            self.assertEqual(client._create_args["max_tokens"], 1024)

        with patch.dict(os.environ, {"GROQ_API_KEY": ""}, clear=False):
            with self.assertRaisesRegex(ValueError, "GROQ_API_KEY"):
                build_model_client("groq")

    def test_critic_rejects_draft_then_accepts_revised_answer(self) -> None:
        client = ScriptedModelClient(
            [
                "Factory Method creates one instance. DRAFT",
                "REVISIONS NEEDED: Wrong claim — Singleton creates one instance [S1].",
                "Factory Method delegates creation [S1]; Singleton keeps one instance [S2]. REVISED",
                "ACCEPTED",
            ]
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            res = asyncio.run(
                run_debate(
                    "Factory Method vs Singleton?",
                    model_client=client,
                    context="[S1] p.8 Factory Method\n[S2] p.21 Singleton",
                    max_turns=4,
                    output_dir=Path(tmpdir),
                )
            )
            self.assertEqual(res["turns"], 4)
            self.assertTrue(res["critic_rejected"])
            self.assertTrue(res["accepted"])
            self.assertTrue(Path(res["transcript_path"]).exists())
            saved = Path(res["transcript_path"]).read_text(encoding="utf-8")
            self.assertIn("REVISIONS NEEDED", saved)
            self.assertIn("ACCEPTED", saved)

    def test_debate_stops_at_max_turns_without_acceptance(self) -> None:
        client = ScriptedModelClient(
            [
                "Draft 1 [S1]. DRAFT",
                "REVISIONS NEEDED: Missing detail.",
                "Revised 1 [S1]. REVISED",
                "REVISIONS NEEDED: Still missing page.",
                "Should not run.",
            ]
        )
        res = asyncio.run(
            run_debate(
                "Q?",
                model_client=client,
                context="[S1] p.8",
                max_turns=4,
                output_dir=None,
            )
        )
        self.assertEqual(res["turns"], 4)
        self.assertFalse(res["accepted"])
        self.assertTrue(res["critic_rejected"])
        self.assertEqual(client.calls, 4)

    def test_build_debate_works_inside_running_event_loop(self) -> None:
        async def call_sync() -> dict:
            client = ScriptedModelClient(["Ans [S1]. DRAFT", "ACCEPTED"])
            return build_debate(
                "Q?",
                model_client=client,
                context="[S1] p.8",
                output_dir=None,
            )

        res = asyncio.run(call_sync())
        self.assertTrue(res["accepted"])
        self.assertEqual(res["turns"], 2)


if __name__ == "__main__":
    unittest.main()
