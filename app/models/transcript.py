
from pydantic import BaseModel


class TranscriptSegment(BaseModel):
    video_id: str
    start: float
    end: float
    text: str
