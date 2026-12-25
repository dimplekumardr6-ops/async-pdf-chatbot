from typing import Any
from uuid import uuid4

import streamlit as st


def initialize_session() -> None:
    defaults: dict[str, Any] = {
        "authenticated": False,
        "access_token": None,
        "refresh_token": None,
        "current_user": None,
        "documents": [],
        "selected_document_id": None,
        "conversations": {},
        "conversation_order": [],
        "active_conversation_id": None,
        "page": "Dashboard",
        "auth_notice": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def create_conversation(document_id: int | None) -> dict[str, Any]:
    conversation_id = str(uuid4())
    conversation = {
        "id": conversation_id,
        "thread_id": None,
        "document_id": document_id,
        "title": "New chat",
        "messages": [],
    }
    st.session_state.conversations[conversation_id] = conversation
    st.session_state.conversation_order.insert(0, conversation_id)
    st.session_state.active_conversation_id = conversation_id
    return conversation


def select_conversation(conversation_id: str) -> None:
    conversation = st.session_state.conversations.get(conversation_id)
    if conversation is None:
        return
    st.session_state.active_conversation_id = conversation_id
    st.session_state.selected_document_id = conversation["document_id"]


def conversation_for_document(document_id: int) -> dict[str, Any] | None:
    active_id = st.session_state.active_conversation_id
    active = st.session_state.conversations.get(active_id)
    if active and active["document_id"] == document_id:
        return active

    for conversation_id in st.session_state.conversation_order:
        conversation = st.session_state.conversations.get(conversation_id)
        if conversation and conversation["document_id"] == document_id:
            st.session_state.active_conversation_id = conversation_id
            return conversation
    return None


def remove_document_conversations(document_id: int) -> None:
    removed = {
        conversation_id
        for conversation_id, conversation in st.session_state.conversations.items()
        if conversation["document_id"] == document_id
    }
    for conversation_id in removed:
        del st.session_state.conversations[conversation_id]
    st.session_state.conversation_order = [
        conversation_id
        for conversation_id in st.session_state.conversation_order
        if conversation_id not in removed
    ]
    if st.session_state.active_conversation_id in removed:
        st.session_state.active_conversation_id = None


def clear_authentication() -> None:
    st.session_state.authenticated = False
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.current_user = None
    st.session_state.documents = []
    st.session_state.selected_document_id = None
    st.session_state.conversations = {}
    st.session_state.conversation_order = []
    st.session_state.active_conversation_id = None
    st.session_state.page = "Dashboard"
