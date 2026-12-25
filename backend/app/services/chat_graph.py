
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import HumanMessage, AIMessage

from app.services.chat_service import ChatState


# 1. Create memory
memory = InMemorySaver()


# 2. Create graph
graph = StateGraph(ChatState)


# 3. Build graph
def chat_node(state: ChatState):
    return {
        "messages": [
            HumanMessage(content=state["question"])
        ]
    }

graph.add_node("chat", chat_node)

graph.add_edge(START, "chat")
graph.add_edge("chat", END)


# 4. Compile graph with memory
chat_graph = graph.compile(checkpointer=memory)

# Retrieve conversation history
async def get_chat_history(config):

    state = await chat_graph.aget_state(config)

    if not state.values:
        return []

    return state.values.get("messages", [])


# Save AI response
async def save_ai_response(config, answer: str):

    await chat_graph.aupdate_state(
        config,
        {
            "messages": [
                AIMessage(content=answer)
            ]
        }
    )
