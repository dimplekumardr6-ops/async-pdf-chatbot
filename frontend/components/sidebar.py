
from typing import Any, Callable

import streamlit as st

from api.client import APIClient
from utils.session import create_conversation, select_conversation


PAGES = ("Dashboard", "Chat", "Documents", "Profile")


def render_sidebar(
    documents: list[dict[str, Any]],
    client: APIClient,
    logout_callback: Callable[[APIClient], None],
) -> None:

    with st.sidebar:
        st.markdown("# 📚 DocuChat")
        st.caption("Your AI document assistant")
        st.divider()

        # Create document lookup
        document_by_id = {
            document["document_id"]: document
            for document in documents
        }

        document_ids = list(document_by_id)

        # Document selection
        st.markdown("#### Your documents")

        if document_ids:

            current_id = st.session_state.get("selected_document_id")

            # Synchronize selection before creating the widget
            if current_id not in document_by_id:
                st.session_state["selected_document_id"] = document_ids[0]

            st.selectbox(
                "Select a document",
                options=document_ids,
                format_func=lambda document_id: (
                    f"{document_by_id[document_id]['filename']} "
                    f"· {document_by_id[document_id]['status']}"
                ),
                key="selected_document_id",
                label_visibility="collapsed",
            )

        else:
            # No documents available
            st.session_state["selected_document_id"] = None
            st.caption("Upload a document to start a chat.")

        # New conversation
        if st.button(
            "＋ New chat",
            use_container_width=True,
            type="primary",
            disabled=not document_ids,
        ):
            create_conversation(
                st.session_state.selected_document_id
            )
            st.session_state.page = "Chat"
            st.rerun()

        st.markdown("#### Conversations")

        rendered_conversations = 0

        for conversation_id in st.session_state.conversation_order:

            conversation = st.session_state.conversations.get(
                conversation_id
            )

            if conversation is None:
                continue

            document = document_by_id.get(
                conversation["document_id"]
            )

            if document is None:
                continue

            label = conversation["title"]

            if conversation["id"] == st.session_state.active_conversation_id:
                label = f"● {label}"

            if st.button(
                label,
                key=f"conversation_{conversation_id}",
                use_container_width=True,
                help=document["filename"],
                on_click=select_conversation,
                args=(conversation_id,),
                ):
                st.session_state.page = "Chat"
                st.rerun()

            rendered_conversations += 1

        if not rendered_conversations:
            st.caption("Your conversations will appear here.")

        st.divider()

        # Navigation
        st.radio(
            "Navigation",
            options=PAGES,
            key="page",
            label_visibility="collapsed",
        )

        # User information
        user = st.session_state.get("current_user") or {}

        if user.get("username"):
            st.caption(f"Signed in as **{user['username']}**")

        # Logout
        st.button(
            "Log out",
            use_container_width=True,
            on_click=logout_callback,
            args=(client,),
        )
