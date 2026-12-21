
import os
from google import genai
from app.models.chunk import Chunk

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

EMBEDDING_MODEL = "gemini-embedding-001"
VECTOR_DIMENSION = 384


def generate_embeddings(chunks: list[Chunk]):
    """Generate transcript embeddings using Gemini."""

    if not chunks:
        return []

    texts = [chunk.text for chunk in chunks]

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts,
        config={
            "output_dimensionality": VECTOR_DIMENSION
        }
    )

    return [
        embedding.values
        for embedding in response.embeddings
    ]


def generate_query_embedding(question: str):
    """Generate an embedding for a user question."""

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=question,
        config={
            "output_dimensionality": VECTOR_DIMENSION
        }
    )

    return response.embeddings[0].values
