
import json
from pathlib import Path

from app.models.transcript import TranscriptSegment
from app.core.config import TRANSCRIPTS_DIR


def save_transcript(
    video_id: str,
    transcript: list[TranscriptSegment]
) -> str:
    """
    Save transcript segments as a JSON file.
    """

    output_path = TRANSCRIPTS_DIR / f"{video_id}.json"

    data = [
        segment.model_dump()
        for segment in transcript
    ]

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    return str(output_path)

def load_transcript(video_id: str) -> list[TranscriptSegment]:
    """
    Load transcript segments from a JSON file.
    """

    file_path = TRANSCRIPTS_DIR / f"{video_id}.json"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Transcript not found for video: {video_id}"
        )

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return [
        TranscriptSegment(**segment)
        for segment in data
    ]
