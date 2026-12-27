
from langchain_huggingface import HuggingFaceEmbeddings

from app.config import settings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"token": settings.HF_TOKEN},
)


def generate_embeddings(chunks: list[str]):

    vectors = embeddings.embed_documents(chunks)

    return vectors


def generate_query_embedding(question: str):

    vector = embeddings.embed_query(question)
    
    return vector