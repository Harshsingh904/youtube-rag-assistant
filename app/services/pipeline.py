from pathlib import Path

from app.services.storage import save_transcript, load_transcript
from app.services.youtube import extract_video_info, download_audio
from app.services.transcription import transcribe_audio


def process_youtube_video(url: str):
    """
    Complete YouTube processing pipeline:
    1. Extract video metadata
    2. Download audio
    3. Check for an existing transcript
    4. Transcribe if no transcript exists
    5. Save the transcript
    """

    print("Extracting video information...")
    video = extract_video_info(url)

    print(f"Video found: {video.title}")

    transcript_path = Path("data/transcripts") / f"{video.video_id}.json"

    if transcript_path.exists():

        print("Existing transcript found. Loading...")
        transcript = load_transcript(video.video_id)

    else:

        print("Downloading audio...")
        audio_path = download_audio(url)

        print(f"Audio saved: {audio_path}")

        print("Transcribing audio...")
        transcript = transcribe_audio(
            audio_path=audio_path,
            video_id=video.video_id
        )

        print(f"Transcription completed: {len(transcript)} segments")

        print("Saving transcript...")
        saved_path = save_transcript(
            video_id=video.video_id,
            transcript=transcript
        )

        print(f"Transcript saved: {saved_path}")

    return {
        "video": video,
        "transcript": transcript,
        "transcript_path": str(transcript_path)
    }
