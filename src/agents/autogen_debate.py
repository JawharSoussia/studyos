"""Answerer vs Critic debate over a course question using AutoGen 0.7.5."""

from __future__ import annotations

import argparse
import asyncio
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.messages import TextMessage
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_core.models import ChatCompletionClient

from src.agents.autogen_config import build_model_client
from src.rag.chain import format_docs
from src.rag.llm_factory import DEFAULT_PROVIDER, PROVIDERS, Provider
from src.rag.vectorstore import load_vectorstore

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "outputs"
MAX_TURNS = 4
ACCEPTED_RE = re.compile(r"\bACCEPTED\b")
REJECTED_RE = re.compile(r"\bREVISIONS\s+NEEDED\b", flags=re.IGNORECASE)
CITATION_RE = re.compile(r"(?:\[S\d+\]|\bS\d+\b(?=\s*[:.,;)]|\s|$))")


def get_context(question: str, k: int = 5) -> str:
    """Retrieve cited passages from the local Chroma course-note index."""
    retriever = load_vectorstore().as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(question)
    return format_docs(docs) if docs else "NO NOTES FOUND FOR THIS QUESTION."


def _safe_filename(question: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", question).strip("_")[:60]
    return slug or "debate"


def build_debate_team(
    model_client: ChatCompletionClient,
    max_turns: int = MAX_TURNS,
) -> RoundRobinGroupChat:
    """Create a RoundRobinGroupChat with AnswererAgent and CriticAgent."""
    if max_turns < 1:
        raise ValueError(f"max_turns must be >= 1, got {max_turns}.")

    answerer = AssistantAgent(
        name="AnswererAgent",
        model_client=model_client,
        system_message=(
            "You are a careful study assistant answering a student's question. Rules:\n"
            "1. Use ONLY the provided NOTES CONTEXT. Never invent facts.\n"
            "2. Cite bracketed source labels (e.g., [S1], filename, p.N) for every factual claim.\n"
            "3. If the notes do not cover part of the question, state that plainly.\n"
            "4. When CriticAgent requests revisions, re-check the NOTES CONTEXT and address "
            "every valid critique explicitly (remove unsupported claims, add missing details/citations).\n"
            "5. End every message with either DRAFT (first turn) or REVISED (later turns). "
            "Never write the word ACCEPTED."
        ),
    )

    critic = AssistantAgent(
        name="CriticAgent",
        model_client=model_client,
        system_message=(
            "You are a strict academic fact-checker reviewing AnswererAgent's response "
            "against the NOTES CONTEXT. Rules:\n"
            "1. Verify EVERY claim against the NOTES CONTEXT: is it supported, accurate, "
            "and cited with the right [S#] label, filename, and page number?\n"
            "2. Only flag an issue when you can point to the relevant text in NOTES CONTEXT. "
            "Never invent a source label, claim, or omission. Do not demand that the notes "
            "state a comparison verbatim when the comparison follows directly from cited definitions.\n"
            "3. Flag unsupported claims, wrong citations, or missing citations for factual claims.\n"
            "4. Quote the specific claim and explain the exact issue using the context.\n"
            "5. Do NOT rubber-stamp a first draft unless every claim, caveat, comparison, "
            "and citation is complete and exact.\n"
            "6. If revisions are needed, start with: REVISIONS NEEDED\n"
            "7. If and only if the answer is completely grounded, thorough, and accurately cited, "
            "reply with exactly: ACCEPTED"
        ),
    )

    # MaxMessageTermination counts the initial user seed message + agent replies.
    termination = TextMentionTermination("ACCEPTED") | MaxMessageTermination(
        max_turns + 1
    )
    return RoundRobinGroupChat(
        participants=[answerer, critic],
        termination_condition=termination,
    )


async def run_debate(
    question: str,
    provider: Provider = DEFAULT_PROVIDER,
    model_client: ChatCompletionClient | None = None,
    context: str | None = None,
    max_turns: int = MAX_TURNS,
    k: int = 5,
    output_dir: Path | None = OUTPUT_DIR,
) -> dict[str, Any]:
    """Run an Answerer vs Critic debate and save the Markdown transcript."""
    question = question.strip()
    if not question:
        raise ValueError("Question must not be empty.")

    notes_context = context if context is not None else get_context(question, k=k)
    owns_client = model_client is None
    client = model_client or build_model_client(provider)

    seed = (
        f"NOTES CONTEXT:\n{notes_context}\n\n"
        f"STUDENT QUESTION: {question}\n\n"
        "AnswererAgent: write your first cited answer."
    )

    started = time.perf_counter()
    try:
        team = build_debate_team(client, max_turns=max_turns)
        result = await team.run(task=seed)
    finally:
        if owns_client and hasattr(client, "close"):
            await client.close()
    elapsed = round(time.perf_counter() - started, 1)

    agent_messages: list[tuple[str, str]] = []
    for msg in result.messages:
        if isinstance(msg, TextMessage) and msg.source in (
            "AnswererAgent",
            "CriticAgent",
        ):
            agent_messages.append((msg.source, msg.content.strip()))

    critic_rejected = any(
        speaker == "CriticAgent" and REJECTED_RE.search(content)
        for speaker, content in agent_messages
    )
    accepted = any(
        speaker == "CriticAgent" and ACCEPTED_RE.search(content)
        for speaker, content in agent_messages
    )
    answerer_replies = [
        content for speaker, content in agent_messages if speaker == "AnswererAgent"
    ]
    final_answer = answerer_replies[-1] if answerer_replies else ""

    lines = [
        f"# Debate transcript: {question}",
        "",
        f"- **Provider:** `{provider}`",
        f"- **Agent turns:** {len(agent_messages)} (max {max_turns})",
        f"- **Critic rejected a draft:** {critic_rejected}",
        f"- **Accepted:** {accepted}",
        f"- **Elapsed:** {elapsed}s",
        f"- **Stop reason:** {result.stop_reason}",
        "",
        "---",
        "",
    ]
    for idx, (speaker, content) in enumerate(agent_messages, start=1):
        lines.extend([f"### Turn {idx} — {speaker}", "", content, ""])

    transcript = "\n".join(lines).rstrip() + "\n"
    transcript_path = ""
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"debate_{_safe_filename(question)}.md"
        out_path.write_text(transcript, encoding="utf-8")
        transcript_path = str(out_path)
        print(f"Saved transcript -> {out_path}")

    return {
        "question": question,
        "provider": provider,
        "turns": len(agent_messages),
        "accepted": accepted,
        "critic_rejected": critic_rejected,
        "elapsed_seconds": elapsed,
        "stop_reason": str(result.stop_reason),
        "final_answer": final_answer,
        "citations": len(CITATION_RE.findall(final_answer)),
        "transcript": transcript,
        "transcript_path": transcript_path,
        "messages": agent_messages,
    }


def build_debate(
    question: str,
    provider: Provider = DEFAULT_PROVIDER,
    model_client: ChatCompletionClient | None = None,
    context: str | None = None,
    max_turns: int = MAX_TURNS,
    k: int = 5,
    output_dir: Path | None = OUTPUT_DIR,
) -> dict[str, Any]:
    """Synchronous wrapper for run_debate (safe inside Jupyter event loops)."""
    coro = lambda: run_debate(
        question=question,
        provider=provider,
        model_client=model_client,
        context=context,
        max_turns=max_turns,
        k=k,
        output_dir=output_dir,
    )
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro())
    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(lambda: asyncio.run(coro())).result()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "question",
        nargs="*",
        help="Study question to debate (defaults to Factory Method vs Singleton)",
    )
    parser.add_argument(
        "--provider",
        choices=PROVIDERS,
        default=DEFAULT_PROVIDER,
        help="LLM backend (default: local Ollama; hosted providers may incur cost)",
    )
    parser.add_argument("--max-turns", type=int, default=MAX_TURNS)
    args = parser.parse_args()
    question = (
        " ".join(args.question).strip()
        or "Quelle est la difference entre Factory Method et Singleton ?"
    )
    result = build_debate(question, provider=args.provider, max_turns=args.max_turns)
    print(
        f"Turns={result['turns']} rejected={result['critic_rejected']} "
        f"accepted={result['accepted']} elapsed={result['elapsed_seconds']}s"
    )


if __name__ == "__main__":
    main()
