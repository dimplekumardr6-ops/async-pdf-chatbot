
from typing import Annotated,TypedDict
from pydantic import BaseModel

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class ChatState(TypedDict,total=False):

    # Conversation history
    messages: Annotated[list[BaseMessage], add_messages]

    # Current question
    question: str

    # Document information
    document_id: int
    user_id: int

    # Retrieved PDF content
    retrieved_chunks: list[str]

    # Generated answer
    answer: str
