
import json
from uuid import uuid5, NAMESPACE_URL

from qdrant_client.models import (
    PointStruct,
    Distance,
    VectorParams
)

from app.models.transcript import TranscriptSegment
from app.rag.chunking import create_chunks
from app.rag.embeddings import generate_embeddings
from app.services.vector_store import get_qdrant_client


COLLECTION_NAME = "youtube_transcripts_gemini"
VECTOR_SIZE = 384


def main():
    print("Loading transcript...")

    with open(
        "data/transcripts/aircAruvnKk.json",
        "r",
        encoding="utf-8"
    ) as file:
        data = json.load(file)

    transcript = [
        TranscriptSegment(**item)
        for item in data
    ]

    chunks = create_chunks(transcript)

    print("Chunks generated:", len(chunks))

    print("Generating Gemini embeddings...")

    embeddings = generate_embeddings(chunks)

    if len(embeddings) != len(chunks):
        raise ValueError("Embedding count mismatch")

    print("Connecting to Qdrant...")

    client = get_qdrant_client()

    # Check whether the Gemini collection already exists
    existing_collections = [
        collection.name
        for collection in client.get_collections().collections
    ]

    if COLLECTION_NAME not in existing_collections:
        print("Creating Gemini collection...")

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )
    else:
        print("Gemini collection already exists.")

    points = []

    for chunk, embedding in zip(chunks, embeddings):
        # Deterministic UUID prevents duplicate points on reruns
        point_id = str(
            uuid5(
                NAMESPACE_URL,
                f"{chunk.video_id}:{chunk.chunk_id}"
            )
        )

        points.append(
            PointStruct(
                id=point_id,
                vector=list(embedding),
                payload={
                    "chunk_id": chunk.chunk_id,
                    "video_id": chunk.video_id,
                    "title": chunk.title,
                    "start": chunk.start,
                    "end": chunk.end,
                    "text": chunk.text,
                    "embedding_model": "gemini-embedding-001"
                }
            )
        )

    print("Uploading Gemini embeddings...")

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    print("Migration upload completed!")
    print("Gemini vectors uploaded:", len(points))

    info = client.get_collection(COLLECTION_NAME)

    print("Collection:", COLLECTION_NAME)
    print("Total points:", info.points_count)
    print("Vector size:", info.config.params.vectors.size)


if __name__ == "__main__":
    main()
