

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.rag.retrieval import ask_question
from app.services.ingestion import ingest_youtube_video


# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"


# Create FastAPI application
app = FastAPI(
    title="YouTube RAG Assistant",
    description="Ask questions about YouTube lectures and get timestamped answers.",
    version="1.0.0"
)


# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request models
class QuestionRequest(BaseModel):
    question: str
    video_id: str | None = None


class IngestionRequest(BaseModel):
    video_url: str


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Ask question endpoint
@app.post("/ask")
def ask(request: QuestionRequest):
    try:
        result = ask_question(
            request.question,
            video_id=request.video_id
        )

        return {
            "question": result["question"],
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# Ingest YouTube video endpoint
@app.post("/ingest")
def ingest_video(request: IngestionRequest):
    if not request.video_url.strip():
        raise HTTPException(
            status_code=400,
            detail="YouTube URL cannot be empty."
        )

    try:
        return ingest_youtube_video(request.video_url)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error))


# Serve frontend (keep this LAST)
app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend"
)
