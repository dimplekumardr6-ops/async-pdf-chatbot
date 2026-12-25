
import chromadb

# Create persistent ChromaDB client
client = chromadb.PersistentClient(
    path="chroma_db"
)

# Create or get collection
collection = client.get_or_create_collection(
    name="documents",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(
    chunks: list[str],
    vectors: list[list[float]],
    document_id: int,
    user_id: int
):

    ids = [
        f"doc_{document_id}_chunk_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "document_id": document_id,
            "user_id": user_id,
            "chunk_index": i
        }
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=vectors,
        metadatas=metadatas
    )

    return len(chunks)



def delete_document_chunks(
    document_id: int,
    user_id: int
):
    collection.delete(
        where={
            "$and": [
                {"document_id": document_id},
                {"user_id": user_id}
            ]
        }
    )
