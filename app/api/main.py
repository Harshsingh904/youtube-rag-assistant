
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.rag.retrieval import ask_question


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


# Request model
class QuestionRequest(BaseModel):
    question: str


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Ask question endpoint
@app.post("/ask")
def ask(request: QuestionRequest):
    result = ask_question(request.question)

    return {
        "question": result["question"],
        "answer": result["answer"],
        "sources": result["sources"]
    }


# Serve frontend (keep this LAST)
app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend"
)
