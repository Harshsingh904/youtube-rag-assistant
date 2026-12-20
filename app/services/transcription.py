
from faster_whisper import WhisperModel

from app.models.transcript import TranscriptSegment


def transcribe_audio(audio_path: str, video_id: str) -> list[TranscriptSegment]:
    """
    Convert audio into timestamped transcript segments.
    """

    model = WhisperModel(
        "base",
        device="cpu",
        compute_type="int8"
    )

    segments, info = model.transcribe(
        audio_path,
        beam_size=5
    )

    transcript = []

    for segment in segments:
        transcript.append(
            TranscriptSegment(
                video_id=video_id,
                start=segment.start,
                end=segment.end,
                text=segment.text.strip()
            )
        )

    return transcript
