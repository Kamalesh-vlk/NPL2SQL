# app/main.py

from fastapi import FastAPI
from pydantic import BaseModel

from app.config import API_TITLE, API_DESCRIPTION, API_VERSION
from correction.self_corrector import SelfCorrectingTextToSQL


app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION
)

pipeline = SelfCorrectingTextToSQL()


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "Local Text-to-SQL RAG API is running"
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):
    response = pipeline.run(request.question)

    data = None

    if response["success"] and response["data"] is not None:
        data = response["data"].to_dict(orient="records")

    return {
        "success": response["success"],
        "question": response["question"],
        "intent": response["intent"],
        "original_sql": response["original_sql"],
        "final_sql": response["final_sql"],
        "correction_history": response["correction_history"],
        "error": response["error"],
        "data": data
    }