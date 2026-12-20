
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.rag.retrieval import ask_question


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


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "YouTube RAG Assistant API is running!"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Ask question endpoint
@app.post("/ask")
def ask(request: QuestionRequest):

    result = ask_question(request.question)

    return {
        "question": result["question"],
        "answer": result["answer"],
        "sources": result["sources"]
    }
