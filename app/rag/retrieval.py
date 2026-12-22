
from app.rag.embeddings import generate_query_embedding
from app.services.vector_store import search_chunks
from app.rag.generation import generate_answer


def ask_question(question: str, limit: int = 5, video_id: str = None):
    if not question.strip():
        raise ValueError("Question cannot be empty.")

    query_embedding = generate_query_embedding(question)

    retrieved_chunks = search_chunks(
        query_embedding,
        limit=limit,
        video_id=video_id
    )

    if not retrieved_chunks:
        raise ValueError("No relevant transcript chunks found.")

    answer = generate_answer(question, retrieved_chunks)

    return {
        "question": question,
        "answer": answer,
        "sources": [
            {
                "video_id": chunk.payload["video_id"],
                "title": chunk.payload["title"],
                "start": chunk.payload["start"],
                "end": chunk.payload["end"],
                "text": chunk.payload["text"],
                "score": chunk.score
            }
            for chunk in retrieved_chunks
        ]
    }
