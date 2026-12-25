from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    question: str = Field(min_length=1)

    document_id: int

    thread_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )