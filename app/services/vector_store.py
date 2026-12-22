
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    PayloadSchemaType,
)

from app.core.config import QDRANT_URL, QDRANT_API_KEY


COLLECTION_NAME = "youtube_transcripts_gemini"
VECTOR_SIZE = 384


def get_qdrant_client() -> QdrantClient:
    """Create and return a Qdrant client."""

    if not QDRANT_URL or not QDRANT_API_KEY:
        raise ValueError("Qdrant credentials are missing.")

    return QdrantClient(
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
    )


def test_connection():
    """Test Qdrant connectivity."""

    client = get_qdrant_client()
    collections = client.get_collections()

    print("Qdrant connection successful!")

    for collection in collections.collections:
        print("-", collection.name)

    return client


def create_collection():
    """Create collection and ensure video_id payload index exists."""

    client = get_qdrant_client()

    existing = [
        collection.name
        for collection in client.get_collections().collections
    ]

    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE,
            ),
        )
        print("Collection created successfully!")

    else:
        print(f"Collection '{COLLECTION_NAME}' already exists.")

    # Ensure video_id is indexed for filtering
    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="video_id",
        field_schema=PayloadSchemaType.KEYWORD,
        wait=True,
    )

    print("Payload index for video_id is ready.")


def upload_chunks(chunks, embeddings):
    """Upload transcript chunks and embeddings to Qdrant."""

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count mismatch.")

    if not chunks:
        return

    client = get_qdrant_client()
    points = []

    for chunk, embedding in zip(chunks, embeddings):

        if len(embedding) != VECTOR_SIZE:
            raise ValueError(
                f"Expected {VECTOR_SIZE}-dimensional embedding, "
                f"received {len(embedding)}."
            )

        points.append(
            PointStruct(
                id=str(uuid4()),
                vector=list(embedding),
                payload={
                    "chunk_id": chunk.chunk_id,
                    "video_id": chunk.video_id,
                    "title": chunk.title,
                    "start": chunk.start,
                    "end": chunk.end,
                    "text": chunk.text,
                },
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True,
    )

    print(f"Successfully uploaded {len(points)} chunks!")


def delete_video_chunks(video_id: str):
    """Delete previously indexed chunks belonging to one video."""

    client = get_qdrant_client()

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=Filter(
            must=[
                FieldCondition(
                    key="video_id",
                    match=MatchValue(value=video_id),
                )
            ]
        ),
        wait=True,
    )

    print(f"Deleted previous chunks for video: {video_id}")


def verify_collection():
    """Display collection information."""

    client = get_qdrant_client()

    info = client.get_collection(
        collection_name=COLLECTION_NAME,
    )

    print("Collection:", COLLECTION_NAME)
    print("Stored points:", info.points_count)
    print("Vector size:", info.config.params.vectors.size)



def search_chunks(query_embedding, limit=5, video_id=None):
    if len(query_embedding) != VECTOR_SIZE:
        raise ValueError(
            f"Expected {VECTOR_SIZE}-dimensional query embedding."
        )

    client = get_qdrant_client()

    query_filter = None

    if video_id:
        query_filter = Filter(
            must=[
                FieldCondition(
                    key="video_id",
                    match=MatchValue(value=video_id)
                )
            ]
        )

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=list(query_embedding),
        query_filter=query_filter,
        limit=limit,
        with_payload=True
    ).points

    return results
