
from pydantic import BaseModel


class Chunk(BaseModel):
    chunk_id: str
    video_id: str
    title: str
    start: float
    end: float
    text: str

