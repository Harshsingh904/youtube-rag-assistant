
import json
import re
from urllib.request import Request, urlopen

from app.models.video import Video
from app.services.captions import fetch_youtube_captions
from app.rag.chunking import create_chunks
from app.rag.embeddings import generate_embeddings
from app.services.vector_store import (
    create_collection,
    delete_video_chunks,
    upload_chunks,
)


def extract_video_id(url: str) -> str:
    """Extract a YouTube video ID from supported URL formats."""

    patterns = [
        r"(?:youtube\.com/watch\?v=)([a-zA-Z0-9_-]{11})",
        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/embed/)([a-zA-Z0-9_-]{11})",
    ]

    for pattern in patterns:
        match = re.search(pattern, url)

        if match:
            return match.group(1)

    raise ValueError("Invalid or unsupported YouTube URL.")


def get_video_info(url: str) -> Video:
    """Get basic video information using YouTube oEmbed."""

    video_id = extract_video_id(url)

    request = Request(
        f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json",
        headers={"User-Agent": "Mozilla/5.0"},
    )

    try:
        with urlopen(request, timeout=15) as response:
            info = json.loads(response.read().decode("utf-8"))

    except Exception as error:
        raise RuntimeError(
            f"Unable to retrieve YouTube video information: {error}"
        ) from error

    return Video(
        video_id=video_id,
        title=info["title"],
        url=f"https://www.youtube.com/watch?v={video_id}",
        channel=info.get("author_name"),
    )


def ingest_youtube_video(url: str) -> dict:
    """Fetch captions, chunk them, embed them, and store them in Qdrant."""

    video = get_video_info(url)

    transcript = fetch_youtube_captions(video.video_id)

    chunks = create_chunks(
        transcript=transcript,
        title=video.title,
    )

    if not chunks:
        raise ValueError("No transcript chunks were generated.")

    embeddings = generate_embeddings(chunks)

    create_collection()

    # Remove old chunks so re-ingestion does not create duplicates.
    delete_video_chunks(video.video_id)

    upload_chunks(chunks, embeddings)

    return {
        "video_id": video.video_id,
        "title": video.title,
        "channel": video.channel,
        "chunks_indexed": len(chunks),
        "status": "success",
    }
