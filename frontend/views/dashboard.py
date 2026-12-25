from typing import Any

import streamlit as st


def render_dashboard(documents: list[dict[str, Any]]) -> None:
    st.title("Welcome to DocuChat")
    st.markdown(
        '<p class="page-subtitle">A focused workspace for your documents '
        "and questions.</p>",
        unsafe_allow_html=True,
    )
    completed = sum(
        document["status"] == "completed" for document in documents
    )
    failed = sum(document["status"] == "failed" for document in documents)
    first, second, third = st.columns(3)
    first.metric("Documents", len(documents))
    second.metric("Ready to chat", completed)
    third.metric("Processing failed", failed)

    st.markdown("### Your workspace")
    if not documents:
        st.info("Upload a PDF, DOCX, or TXT file to start.")
    else:
        st.write(
            "Choose a document in the sidebar to open a conversation. "
            "Use **Documents** to upload, refresh processing status, or delete files."
        )
