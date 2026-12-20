from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from app.core.config import QDRANT_URL, QDRANT_API_KEY
from qdrant_client.models import SearchParams

COLLECTION_NAME = "youtube_transcripts"
VECTOR_SIZE = 384


def get_qdrant_client():
    if not QDRANT_URL or not QDRANT_API_KEY:
        raise ValueError("Qdrant credentials are missing.")

    return QdrantClient(
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY
    )


def test_connection():
    client = get_qdrant_client()
    collections = client.get_collections()

    print("Qdrant connection successful!")

    for collection in collections.collections:
        print("-", collection.name)

    return client


def create_collection():
    client = get_qdrant_client()

    existing = [
        collection.name
        for collection in client.get_collections().collections
    ]

    if COLLECTION_NAME in existing:
        print(f"Collection '{COLLECTION_NAME}' already exists.")
        return

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=VECTOR_SIZE,
            distance=Distance.COSINE
        )
    )

    print("Collection created successfully!")


def upload_chunks(chunks, embeddings):
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count mismatch.")

    client = get_qdrant_client()
    points = []

    for chunk, embedding in zip(chunks, embeddings):
        points.append(
            PointStruct(
                id=str(uuid4()),
                vector=embedding.tolist(),
                payload={
                    "chunk_id": chunk.chunk_id,
                    "video_id": chunk.video_id,
                    "title": chunk.title,
                    "start": chunk.start,
                    "end": chunk.end,
                    "text": chunk.text
                }
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    print(f"Successfully uploaded {len(points)} chunks!")


def verify_collection():
    client = get_qdrant_client()

    info = client.get_collection(
        collection_name=COLLECTION_NAME
    )

    print("Collection:", COLLECTION_NAME)
    print("Stored points:", info.points_count)
    print("Vector size:", info.config.params.vectors.size)

def search_chunks(query_embedding, limit=5):
    """Find the most relevant transcript chunks."""

    client = get_qdrant_client()

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding.tolist(),
        limit=limit,
        with_payload=True
    ).points

    return results