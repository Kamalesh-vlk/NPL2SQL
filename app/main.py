# app/main.py

"""
FastAPI backend.

WHY THIS FILE IS USED:
- Exposes Text-to-SQL as an API.
- Streamlit UI or Postman can call this API.
"""

from fastapi import FastAPI
from pydantic import BaseModel

from app.config import API_TITLE, API_DESCRIPTION, API_VERSION
from correction.self_corrector import SelfCorrectingTextToSQL


app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION
)

# Create pipeline object once when API starts
pipeline = SelfCorrectingTextToSQL()


class QuestionRequest(BaseModel):
    """
    Request body model for /ask endpoint.

    Example JSON:
    {
        "question": "Which products generate highest sales?"
    }
    """

    question: str


@app.get("/")
def home():
    """
    Health check endpoint.
    """

    return {
        "message": "Local Text-to-SQL RAG API is running"
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):
    """
    Main Text-to-SQL endpoint.

    Steps:
    1. Takes user question
    2. Runs pipeline
    3. Converts DataFrame result to JSON
    4. Returns SQL + data
    """

    response = pipeline.run(request.question)

    data = None

    if response["success"] and response["data"] is not None:
        data = response["data"].to_dict(orient="records")

    return {
        "success": response["success"],
        "question": response["question"],
        "sql": response["sql"],
        "error": response["error"],
        "data": data
    }