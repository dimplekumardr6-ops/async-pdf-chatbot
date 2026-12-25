from unittest.mock import AsyncMock

import pytest

from app.services import answer_generator
from langchain_core.messages import HumanMessage, AIMessage


@pytest.mark.asyncio
async def test_generate_answer_receives_history(monkeypatch):

    previous_history = [
        HumanMessage(content="What is FastAPI?"),
        AIMessage(content="FastAPI is a Python framework.")
    ]

    mock_chain = type("MockChain", (), {})()

    async def fake_astream(values):
        assert values["question"] == "What are its advantages?"
        assert values["chat_history"] == previous_history
        assert "context" in values
        yield "It provides automatic documentation."

    mock_chain.astream = fake_astream

    monkeypatch.setattr(answer_generator, "chain", mock_chain)

    result = []

    async for chunk in answer_generator.generate_answer(
        "What are its advantages?",
        ["FastAPI supports automatic API documentation."],
        previous_history
    ):
        result.append(chunk)

    assert "".join(result) == "It provides automatic documentation."