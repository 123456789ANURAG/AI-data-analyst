"""
main.py
FastAPI backend exposing the RAG + SQL engine as REST endpoints.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")
from rag.rag_engine import answer_question, get_schema

app = FastAPI(
    title="AI Data Analyst API",
    description="RAG + SQL natural language interface to structured databases",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    question:  str
    sql:       str
    row_count: int
    results:   list[dict]
    insight:   str | None
    error:     str | None


@app.get("/health")
def health():
    return {"status": "ok", "service": "AI Data Analyst"}


@app.get("/schema")
def schema():
    """Returns the current database schema."""
    return {"schema": get_schema()}


@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    """
    Accepts a natural language question and returns:
    - the generated SQL
    - query results
    - an AI-generated business insight
    """
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    result = answer_question(req.question)

    return QueryResponse(
        question  = req.question,
        sql       = result["sql"],
        row_count = len(result["results"]),
        results   = result["results"][:50],     # cap at 50 for API response
        insight   = result["insight"],
        error     = result["error"],
    )


@app.get("/sample-questions")
def sample_questions():
    """Returns example questions users can ask."""
    return {
        "questions": [
            "Which region has the highest total revenue?",
            "What are the top 5 best-selling products by quantity?",
            "Show me monthly revenue trend for 2024",
            "Which customer segment generates the most profit?",
            "What is the average order value by region?",
            "Which product category has the lowest profit margin?",
            "How many customers signed up each month in 2023?",
            "Which employees are in the Sales department?",
            "Show me total sales by category",
            "What is the discount impact on revenue?",
        ]
    }
