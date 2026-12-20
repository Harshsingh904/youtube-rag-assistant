from pathlib import Path

import yt_dlp
from yt_dlp.utils import DownloadError

from app.models.video import Video


def extract_video_info(url: str) -> Video:
    """Extract YouTube video metadata without downloading."""

    options = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "js_runtimes": {"deno": {}},
        "remote_components": {"ejs:github"},
    }

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)

        if not info:
            raise ValueError("No video information was returned.")

        return Video(
            video_id=info["id"],
            title=info["title"],
            url=info.get("webpage_url", url),
            channel=info.get("channel") or info.get("uploader"),
            duration=info.get("duration"),
            description=info.get("description"),
        )

    except DownloadError as error:
        raise RuntimeError(
            f"Unable to extract YouTube video information: {error}"
        ) from error


def download_audio(url: str, output_dir: str = "data/audio") -> str:
    """Download YouTube audio and return its file path."""

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    options = {
        "format": "bestaudio[language=en]/bestaudio",
        "outtmpl": str(output_path / "%(id)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "js_runtimes": {"deno": {}},
        "remote_components": {"ejs:github"},
    }

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            audio_path = ydl.prepare_filename(info)

        return audio_path

    except DownloadError as error:
        raise RuntimeError(
            f"Unable to download YouTube audio: {error}"
        ) from error