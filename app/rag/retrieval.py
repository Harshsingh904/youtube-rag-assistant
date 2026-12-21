
from app.rag.embeddings import generate_query_embedding
from app.services.vector_store import search_chunks
from app.rag.generation import generate_answer


def ask_question(question: str, limit: int = 5):
    """
    Complete RAG pipeline:
    1. Generate question embedding using Gemini
    2. Retrieve relevant chunks from Qdrant
    3. Generate answer using Groq
    """

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    print("Generating question embedding...")

    query_embedding = generate_query_embedding(question)

    print("Searching Qdrant...")

    retrieved_chunks = search_chunks(
        query_embedding,
        limit=limit
    )

    print("Generating answer...")

    answer = generate_answer(
        question,
        retrieved_chunks
    )

    return {
        "question": question,
        "answer": answer,
        "sources": [
            {
                "start": chunk.payload["start"],
                "end": chunk.payload["end"],
                "text": chunk.payload["text"],
                "score": chunk.score
            }
            for chunk in retrieved_chunks
        ]
    }
