from typing import Any

import streamlit as st

from api.chat_api import chat_with_document
from api.client import APIClient, APIError, SessionExpiredError
from utils.session import (
    conversation_for_document,
    create_conversation,
)


def _render_message(message: dict[str, Any]) -> None:
    role = message["role"]
    with st.chat_message(role):
        st.markdown(message["content"])
        if message.get("interrupted"):
            st.caption("This response was interrupted.")


def render_chat(client: APIClient, documents: list[dict[str, Any]]) -> None:
    st.title("Chat with your documents")
    selected_id = st.session_state.selected_document_id
    document = next(
        (
            item for item in documents
            if item["document_id"] == selected_id
        ),
        None,
    )

    if document is None:
        st.info("Upload a document, then select it in the sidebar to begin.")
        return

    st.caption(f"Selected document: **{document['filename']}** · {document['status']}")
    if document["status"] != "completed":
        st.info(
            "This document is still being processed. Refresh the document list "
            "after processing completes."
        )
        return

    conversation = conversation_for_document(selected_id)
    if conversation is None:
        conversation = create_conversation(selected_id)

    if not conversation["messages"]:
        st.markdown(
            """
            <div class="welcome-card">
                <div class="welcome-icon">✦</div>
                <h3>Ask anything about your document</h3>
                <p>Answers are grounded in the content of the selected file.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    for message in conversation["messages"]:
        _render_message(message)

    question = st.chat_input("Ask a question about this document…")
    if not question:
        return
    question = question.strip()
    if not question:
        st.warning("Please enter a question.")
        return

    user_message = {"role": "user", "content": question}
    conversation["messages"].append(user_message)
    if conversation["title"] == "New chat":
        conversation["title"] = question[:42] + ("…" if len(question) > 42 else "")
    _render_message(user_message)

    answer_parts: list[str] = []
    try:
        with st.spinner("Searching your document…"):
            stream = chat_with_document(
                client=client,
                document_id=selected_id,
                question=question,
                thread_id=conversation["thread_id"],
                on_thread_id=lambda thread_id: conversation.update(
                    {"thread_id": thread_id}
                ),
            )
            with st.chat_message("assistant"):
                response_slot = st.empty()
                for chunk in stream:
                    answer_parts.append(chunk)
                    response_slot.markdown("".join(answer_parts) + "▌")
                response_slot.markdown("".join(answer_parts))

        conversation["messages"].append({
            "role": "assistant",
            "content": "".join(answer_parts),
        })
    except SessionExpiredError:
        st.session_state.auth_notice = "Your session expired. Please sign in again."
        st.rerun()
    except APIError as exc:
        if answer_parts:
            conversation["messages"].append({
                "role": "assistant",
                "content": "".join(answer_parts),
                "interrupted": True,
            })
        st.error(exc.message)
