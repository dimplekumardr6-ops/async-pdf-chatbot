
import asyncio

from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models.document import Document

from app.services.document_processor import (
    extract_document_text,
    split_document_text
)

from app.vectorstore.embeddings import generate_embeddings
from app.vectorstore.chroma import store_chunks


async def process_document(
    file_path: str,
    document_id: int,
    user_id: int
):
    async with AsyncSessionLocal() as db:

        result = await db.execute(
            select(Document).where(
                Document.id == document_id,
                Document.user_id == user_id
            )
        )

        document = result.scalar_one_or_none()

        if document is None:
            return

        try:
            # Step 1: Update status
            document.status = "processing"
            await db.commit()

            # Step 2: Extract text
            text = await extract_document_text(file_path)

            # Step 3: Split text into chunks
            chunks = split_document_text(text)

            if not chunks:
                raise ValueError("No text chunks generated")

            # Step 4: Generate embeddings
            vectors = await asyncio.to_thread(
                generate_embeddings,
                chunks
            )

            # Step 5: Store chunks in ChromaDB
            stored_count = await asyncio.to_thread(
                store_chunks,
                chunks,
                vectors,
                document_id,
                user_id
            )

            # Step 6: Update status
            document.status = "completed"
            await db.commit()

        except Exception:
            await db.rollback()

            document = await db.get(Document, document_id)

            if document:
                document.status = "failed"
                await db.commit()

            raise
