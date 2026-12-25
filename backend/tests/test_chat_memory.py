import pytest

from langchain_core.messages import HumanMessage, AIMessage

from app.services.chat_graph import (
    chat_graph,
    get_chat_history,
    save_ai_response
)


@pytest.mark.asyncio
async def test_conversation_memory():
    config = {"configurable": {"thread_id": "test_thread_debug"}}

    await chat_graph.ainvoke(
        {"question": "What is FastAPI?"},
        config=config
    )

    history1 = await get_chat_history(config)
    print("After first question:", history1)

    await save_ai_response(
        config,
        "FastAPI is a Python web framework."
    )

    history2 = await get_chat_history(config)
    print("After saving AI response:", history2)

    await chat_graph.ainvoke(
        {"question": "What are its advantages?"},
        config=config
    )

    history3 = await get_chat_history(config)
    print("After second question:", history3)

    assert len(history3) == 3

@pytest.mark.asyncio
async def test_conversation_memory():

    config = {
        "configurable": {
            "thread_id": "test_memory_101"
        }
    }

    # First user question
    await chat_graph.ainvoke(
        {"question": "What is FastAPI?"},
        config=config
    )

    # Save AI response
    await save_ai_response(
        config,
        "FastAPI is a Python web framework."
    )

    # Second user question
    await chat_graph.ainvoke(
        {"question": "What are its advantages?"},
        config=config
    )

    history = await get_chat_history(config)

    assert len(history) == 3

    assert isinstance(history[0], HumanMessage)
    assert isinstance(history[1], AIMessage)
    assert isinstance(history[2], HumanMessage)

    assert history[0].content == "What is FastAPI?"
    assert history[1].content == "FastAPI is a Python web framework."
    assert history[2].content == "What are its advantages?"

@pytest.mark.asyncio
async def test_separate_conversations():

    config_a = {
        "configurable": {
            "thread_id": "python_conversation"
        }
    }

    config_b = {
        "configurable": {
            "thread_id": "java_conversation"
        }
    }

    # Conversation A
    await chat_graph.ainvoke(
        {"question": "What is Python?"},
        config=config_a
    )

    # Conversation B
    await chat_graph.ainvoke(
        {"question": "What is Java?"},
        config=config_b
    )

    history_a = await get_chat_history(config_a)
    history_b = await get_chat_history(config_b)

    assert len(history_a) == 1
    assert len(history_b) == 1

    assert history_a[0].content == "What is Python?"
    assert history_b[0].content == "What is Java?"