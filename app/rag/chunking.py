
from app.models.transcript import TranscriptSegment
from app.models.chunk import Chunk


def create_chunks(
    transcript: list[TranscriptSegment],
    chunk_size: int = 500,
    overlap: int = 50
) -> list[Chunk]:
    """
    Convert transcript segments into overlapping text chunks.
    """

    if not transcript:
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size.")

    chunks = []
    current_segments = []
    current_length = 0
    chunk_id = 0

    for segment in transcript:

        segment_length = len(segment.text)

        if current_segments and current_length + segment_length > chunk_size:

            text = " ".join(s.text for s in current_segments)

            chunks.append(
                Chunk(
                    chunk_id=str(chunk_id),
                    video_id=current_segments[0].video_id,
                    title="YouTube Transcript",
                    start=current_segments[0].start,
                    end=current_segments[-1].end,
                    text=text
                )
            )

            chunk_id += 1

            # Keep complete previous segments for overlap.
            overlap_segments = []
            overlap_length = 0

            for previous in reversed(current_segments):
                if overlap_length + len(previous.text) > overlap:
                    break

                overlap_segments.insert(0, previous)
                overlap_length += len(previous.text)

            current_segments = overlap_segments
            current_length = sum(
                len(s.text) for s in current_segments
            )

        current_segments.append(segment)
        current_length += segment_length

    if current_segments:
        text = " ".join(s.text for s in current_segments)

        chunks.append(
            Chunk(
                chunk_id=str(chunk_id),
                video_id=current_segments[0].video_id,
                title="YouTube Transcript",
                start=current_segments[0].start,
                end=current_segments[-1].end,
                text=text
            )
        )

    return chunks
