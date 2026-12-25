
import uuid
import pytest

from app.models.document import Document
from app.routers import chat as chat_router


@pytest.mark.asyncio
async def test_chat_endpoint_preserves_conversation(
    authenticated_client,
    db_session,
    monkeypatch,
    tmp_path
):
    client, user = authenticated_client

    sample_file = tmp_path / "sample.txt"
    sample_file.write_text(
    "Sample PDF content about FastAPI.",
    encoding="utf-8"
)

    # Create a completed document
    document = Document(
        user_id=user.id,
        filename="sample.txt",
        file_path=str(sample_file),
        status="completed"
    )

    db_session.add(document)
    await db_session.commit()
    await db_session.refresh(document)

    # Mock PDF retrieval
    async def mock_retrieval(question, document_id, user_id):
        return ["Sample PDF content about FastAPI."]

    monkeypatch.setattr(
        chat_router,
        "retrieve_relevant_chunks",
        mock_retrieval
    )

    # Capture the history received by the answer generator
    received_histories = []

    async def mock_generate_answer(
        question,
        retrieved_chunks,
        chat_history
    ):
        received_histories.append(list(chat_history))

        if question == "What is FastAPI?":
            yield "FastAPI is a Python web framework."
        else:
            yield "It provides automatic API documentation."

    monkeypatch.setattr(
        chat_router,
        "generate_answer",
        mock_generate_answer
    )

    thread_id = str(uuid.uuid4())

    # First request
    response1 = await client.post(
        "/chat/",
        json={
            "question": "What is FastAPI?",
            "document_id": document.id,
            "thread_id": thread_id
        }
    )

    assert response1.status_code == 200
    assert response1.text == "FastAPI is a Python web framework."
    assert response1.headers["X-Thread-ID"] == thread_id

    # Second request using the same thread ID
    response2 = await client.post(
        "/chat/",
        json={
            "question": "What are its advantages?",
            "document_id": document.id,
            "thread_id": thread_id
        }
    )

    assert response2.status_code == 200

    assert response2.text == (
        "It provides automatic API documentation."
    )

    # First request should have no previous history
    assert len(received_histories[0]) == 0

    # Second request should receive the previous conversation
    second_history = received_histories[1]

    assert len(second_history) == 2

    assert second_history[0].content == "What is FastAPI?"

    assert (
        second_history[1].content
        == "FastAPI is a Python web framework."
    )
