"""Streamlit front-end for StudyOS."""

from __future__ import annotations

import os

import requests
import streamlit as st

API_URL = os.getenv("STUDYOS_API_URL", "http://localhost:8000")

st.set_page_config(page_title="StudyOS", page_icon="", layout="wide")

st.title("StudyOS — your AI study companion")
st.caption("Ask anything from your course notes. Answers include citations.")

with st.sidebar:
    st.header("Settings")
    provider = st.radio("LLM provider", ["ollama", "groq", "openai", "mistral"], index=0)
    k = st.slider("Retrieved chunks (k)", 2, 10, 4)
    st.divider()
    st.markdown(
        "**Try:**\n- Que fait le pattern Factory Method ?\n- Explique le principe de composition\n"
        "- Summarize the main topics of my notes"
    )

chat_tab, study_tab = st.tabs(["Chat", "Study Plan & Quiz"])

with chat_tab:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    question = st.chat_input("Ask a question about your notes...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"), st.spinner("Searching your notes..."):
            try:
                r = requests.post(
                    f"{API_URL}/ask",
                    json={"question": question, "provider": provider, "k": k},
                    timeout=120,
                )
                r.raise_for_status()
                answer = r.json()["answer"]
            except requests.RequestException as exc:
                answer = f" API error: {exc}. Is the FastAPI service running at {API_URL}?"
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

with study_tab:
    st.subheader("Generate a study plan and quiz")
    topic = st.text_input(
        "Topic",
        placeholder="e.g. Factory Method, Composition, Singleton",
    )

    if st.button("Generate study material", type="primary", disabled=not topic.strip()):
        with st.spinner("Building research, study plan, and quiz..."):
            try:
                response = requests.post(
                    f"{API_URL}/studyplan",
                    json={"topic": topic.strip(), "provider": provider},
                    timeout=600,
                )
                response.raise_for_status()
                material = response.json()
            except requests.RequestException as exc:
                st.error(
                    f"API error: {exc}. Is the FastAPI service running at {API_URL}?"
                )
            else:
                plan_col, quiz_col = st.columns(2)
                with plan_col:
                    st.markdown("### Study plan")
                    st.markdown(material["study_plan"])
                with quiz_col:
                    st.markdown("### Quiz")
                    st.markdown(material["quiz"])
                with st.expander("Research notes"):
                    st.markdown(material["research"])