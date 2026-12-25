
from langchain_huggingface import HuggingFaceEmbeddings


embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def generate_embeddings(chunks: list[str]):

    vectors = embeddings.embed_documents(chunks)

    return vectors


def generate_query_embedding(question: str):

    vector = embeddings.embed_query(question)
    
    return vector