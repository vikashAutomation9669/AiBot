"""Streamlit frontend for the AI chatbot."""

import json
import os
from pathlib import Path

import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

API_URL = os.getenv("STREAMLIT_API_URL", "http://localhost:8000")


def parse_sse_line(line: str) -> tuple[str | None, dict | None]:
    """Parse a single SSE line into event type and data."""
    if line.startswith("event:"):
        return line.split(":", 1)[1].strip(), None
    if line.startswith("data:"):
        try:
            return None, json.loads(line.split(":", 1)[1].strip())
        except json.JSONDecodeError:
            return None, None
    return None, None


def stream_chat(message: str, conversation_id: str | None, use_rag: bool):
    """Yield token chunks from the streaming chat endpoint."""
    payload = {
        "message": message,
        "conversation_id": conversation_id,
        "use_rag": use_rag,
        "stream": True,
    }
    with httpx.Client(timeout=120.0) as client:
        with client.stream("POST", f"{API_URL}/api/v1/chat", json=payload) as response:
            response.raise_for_status()
            current_event = None
            for line in response.iter_lines():
                if not line:
                    continue
                event, data = parse_sse_line(line)
                if event:
                    current_event = event
                elif data and current_event:
                    yield current_event, data
                    current_event = None


def upload_pdf(file) -> dict:
    with httpx.Client(timeout=120.0) as client:
        response = client.post(
            f"{API_URL}/api/v1/documents/upload",
            files={"file": (file.name, file.getvalue(), "application/pdf")},
        )
        response.raise_for_status()
        return response.json()


def main() -> None:
    st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="wide")

    st.title("AI Chatbot")
    st.caption("RAG · Tools · Streaming · Conversation Memory")

    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None

    with st.sidebar:
        st.header("Settings")
        use_rag = st.toggle("Use RAG (knowledge base)", value=False)
        st.divider()
        st.caption(f"API: `{API_URL}`")
        st.divider()
        st.subheader("Upload PDF")
        uploaded = st.file_uploader("Add document to knowledge base", type=["pdf"])
        if uploaded and st.button("Index PDF"):
            with st.spinner("Indexing document..."):
                try:
                    result = upload_pdf(uploaded)
                    st.success(
                        f"Indexed **{result['filename']}** "
                        f"({result['pages']} pages → {result['chunks']} chunks)"
                    )
                except httpx.HTTPError as exc:
                    st.error(f"Upload failed: {exc}")

        if st.button("New conversation"):
            st.session_state.messages = []
            st.session_state.conversation_id = None
            st.rerun()

        if st.session_state.conversation_id:
            st.text(f"Conversation: {st.session_state.conversation_id[:8]}...")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ask anything..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            placeholder = st.empty()
            full_response = ""

            try:
                for event, data in stream_chat(
                    prompt,
                    st.session_state.conversation_id,
                    use_rag,
                ):
                    if event == "conversation":
                        st.session_state.conversation_id = data.get("conversation_id")
                    elif event == "token":
                        full_response += data.get("content", "")
                        placeholder.markdown(full_response + "▌")
                    elif event == "done":
                        full_response = data.get("content", full_response)
                    elif event == "error":
                        st.error(data.get("message", "Unknown error"))
                        return

                if full_response:
                    placeholder.markdown(full_response)
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
            except httpx.ConnectError:
                st.error(
                    f"Cannot connect to API at **{API_URL}**. "
                    "Start the backend with `docker compose up --build` "
                    "or run `uvicorn run:app --reload` in another terminal."
                )
            except httpx.HTTPError as exc:
                st.error(f"Chat request failed: {exc}")


if __name__ == "__main__":
    main()
