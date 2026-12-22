
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)

from app.models.transcript import TranscriptSegment


def fetch_youtube_captions(
    video_id: str,
    languages: tuple[str, ...] = ("en", "hi"),
) -> list[TranscriptSegment]:
    """
    Fetch available YouTube captions and convert them
    into TranscriptSegment objects.
    """

    if not video_id or not video_id.strip():
        raise ValueError("A valid YouTube video ID is required.")

    try:
        api = YouTubeTranscriptApi()
        fetched_transcript = api.fetch(
            video_id.strip(),
            languages=list(languages),
        )

        transcript = []

        for snippet in fetched_transcript:
            text = snippet.text.strip()

            if not text:
                continue

            transcript.append(
                TranscriptSegment(
                    video_id=video_id,
                    start=float(snippet.start),
                    end=float(snippet.start + snippet.duration),
                    text=text,
                )
            )

        if not transcript:
            raise ValueError("The video transcript is empty.")

        return transcript

    except (TranscriptsDisabled, NoTranscriptFound) as error:
        raise RuntimeError(
            f"No captions are available for video {video_id} "
            "in the requested languages."
        ) from error

    except VideoUnavailable as error:
        raise RuntimeError(
            f"YouTube video {video_id} is unavailable."
        ) from error

    except Exception as error:
        raise RuntimeError(
            f"Failed to fetch YouTube captions: {error}"
        ) from error
