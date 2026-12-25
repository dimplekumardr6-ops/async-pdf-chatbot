
import asyncio
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException,status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.document import Document
from app.schemas.chat import ChatRequest

from app.services.retrieval import retrieve_relevant_chunks
from app.services.answer_generator import generate_answer
from app.services.document_processor import extract_pdf_links,extract_docx_links,extract_txt_links

from app.services.chat_graph import (
    chat_graph,
    get_chat_history,
    save_ai_response
)

from langchain_core.messages import HumanMessage, AIMessage


chat_router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@chat_router.post("/")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):

    # 1. Verify document ownership
    result = await db.execute(
        select(Document).where(
            Document.id == request.document_id,
            Document.user_id == current_user.id
        )
    )

    document = result.scalar_one_or_none()

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    if document.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Document processing is not completed"
        )

    # 2. Generate or reuse conversation thread ID
    thread_id = request.thread_id or str(uuid.uuid4())

    # Scope conversation to authenticated user and document
    internal_thread_id = (
        f"user_{current_user.id}_"
        f"document_{document.id}_"
        f"thread_{thread_id}"
    )

    config = {
        "configurable": {
            "thread_id": internal_thread_id
        }
    }

    # 3. Get previous conversation history
    chat_history = await get_chat_history(config)

    # 4. Save current user question in LangGraph
    await chat_graph.ainvoke(
        {
            "question": request.question
        },
        config=config
    )

    # 5. Retrieve relevant PDF chunks
    retrieved_chunks = await retrieve_relevant_chunks(
        request.question,
        request.document_id,
        current_user.id
    )

    # 6. Extract PDF hyperlinks
    links = []

    file_path = document.file_path
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        links = await asyncio.to_thread(
            extract_pdf_links,
            file_path
        )

    elif extension == ".docx":
        links = await asyncio.to_thread(
            extract_docx_links,
            file_path
        )

    elif extension == ".txt":
        links = await asyncio.to_thread(
            extract_txt_links,
            file_path
        )

    if links:
        link_context = "Clickable hyperlinks found in the PDF:\n"
        link_context += "\n".join(links)
        retrieved_chunks.append(link_context)

    if not retrieved_chunks:
        raise HTTPException(
            status_code=404,
            detail="No relevant content found"
        )

    # 7. Generate and stream answer
    async def response_generator():

        answer_parts = []

        async for chunk in generate_answer(
            request.question,
            retrieved_chunks,
            chat_history
        ):
            answer_parts.append(chunk)
            yield chunk

        # 8. Save AI response after streaming completes
        complete_answer = "".join(answer_parts)

        await save_ai_response(
            config,
            complete_answer
        )

    return StreamingResponse(
        response_generator(),
        media_type="text/plain",
        headers={
            "X-Thread-ID": thread_id
        }
    )
