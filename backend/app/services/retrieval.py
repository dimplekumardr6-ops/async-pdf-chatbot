import asyncio

from app.vectorstore.embeddings import embeddings
from app.vectorstore.chroma import collection


async def retrieve_relevant_chunks(
    question: str,
    document_id: int,
    user_id: int
):
    # Step 1: Convert question into embedding
    question_vector = await asyncio.to_thread(
        embeddings.embed_query,
        question
    )

    # Step 2: Search ChromaDB
    results = await asyncio.to_thread(
        collection.query,
        query_embeddings=[question_vector],
        n_results=6,
        where={
            "$and": [
                {"user_id": user_id},
                {"document_id": document_id}
            ]
        }
    )

    # Step 3: Get retrieved text chunks
    retrieved_chunks = results["documents"][0]

    if not retrieved_chunks:
        return []

    return retrieved_chunks
