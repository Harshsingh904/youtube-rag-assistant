from sentence_transformers import SentenceTransformer

from app.models.chunk import Chunk
from app.core.config import EMBEDDING_MODEL


# Load embedding model
model = SentenceTransformer(EMBEDDING_MODEL)


def generate_embeddings(chunks: list[Chunk]):
    """
    Convert transcript chunks into numerical vectors.
    """

    if not chunks:
        return []

    texts = [chunk.text for chunk in chunks]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    return embeddings