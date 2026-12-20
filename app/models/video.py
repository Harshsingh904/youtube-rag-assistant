
from pydantic import BaseModel, HttpUrl
from typing import Optional


class Video(BaseModel):
    video_id: str
    title: str
    url: HttpUrl
    channel: Optional[str] = None
    duration: Optional[float] = None
    description: Optional[str] = None
