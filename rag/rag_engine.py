"""
rag_engine.py
Core RAG + SQL engine:
  1. Extract schema from the database (schema = "context" for RAG)
  2. Send user question + schema to Gemini → get SQL
  3. Execute SQL on the database
  4. Send results back to Gemini → get prescriptive insight
"""

import sqlite3
import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
MODEL = genai.GenerativeModel("gemini-1.5-flash")

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/business.db")


# ── Schema extraction (the "retrieval" in RAG) ─────────────────────────────────
def get_schema(db_path: str = DB_PATH) -> str:
    """Returns a compact schema string for all tables."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cursor.fetchall()]

    schema_parts = []
    for table in tables:
        cursor.execute(f"PRAGMA table_info({table})")
        cols = cursor.fetchall()
        col_defs = ", ".join(f"{c[1]} ({c[2]})" for c in cols)

        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        row_count = cursor.fetchone()[0]

        schema_parts.append(
            f"Table: {table} ({row_count:,} rows)\n  Columns: {col_defs}"
        )

    conn.close()
    return "\n\n".join(schema_parts)


# ── SQL generation ─────────────────────────────────────────────────────────────
def generate_sql(question: str, schema: str) -> str:
    """Ask Gemini to translate a natural language question into SQL."""
    prompt = f"""You are an expert SQL analyst. Given the database schema below, 
write a valid SQLite SQL query that answers the user's question.

DATABASE SCHEMA:
{schema}

USER QUESTION: {question}

Rules:
- Return ONLY the SQL query, nothing else
- No markdown, no backticks, no explanation
- Use proper SQLite syntax
- Always use table aliases for clarity
- Limit results to 50 rows unless the user asks for all
"""
    response = MODEL.generate_content(prompt)
    sql = response.text.strip()
    # Strip any accidental markdown fences
    sql = re.sub(r"^```sql\s*|^```\s*|```$", "", sql, flags=re.MULTILINE).strip()
    return sql


# ── SQL execution ──────────────────────────────────────────────────────────────
def execute_sql(sql: str, db_path: str = DB_PATH) -> tuple[list[dict], str | None]:
    """
    Execute the SQL query.
    Returns (rows_as_dicts, error_message_or_None).
    """
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(sql)
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows, None
    except Exception as e:
        return [], str(e)


# ── Insight generation ─────────────────────────────────────────────────────────
def generate_insight(question: str, sql: str, results: list[dict]) -> str:
    """Ask Gemini to interpret query results and give prescriptive insights."""
    results_preview = json.dumps(results[:20], indent=2, default=str)

    prompt = f"""You are a senior data analyst. A user asked the following business question,
and we ran a SQL query to retrieve data. Analyze the results and provide:
1. A direct answer to the question (2-3 sentences)
2. Key observations from the data (2-3 bullet points)
3. One prescriptive recommendation for the business

USER QUESTION: {question}

SQL EXECUTED:
{sql}

QUERY RESULTS ({len(results)} rows total, showing first 20):
{results_preview}

Be concise, business-focused, and actionable. Do NOT repeat the raw data.
"""
    response = MODEL.generate_content(prompt)
    return response.text.strip()


# ── Main pipeline ──────────────────────────────────────────────────────────────
def answer_question(question: str) -> dict:
    """
    Full RAG + SQL pipeline.
    Returns a dict with: schema, sql, results, insight, error
    """
    schema = get_schema()

    sql = generate_sql(question, schema)
    results, error = execute_sql(sql)

    if error:
        # Retry once with error context
        retry_prompt = f"""The SQL query failed with error: {error}
Original question: {question}
Failed SQL: {sql}
Schema: {schema}

Fix the SQL query. Return ONLY the corrected SQL, nothing else."""
        response = MODEL.generate_content(retry_prompt)
        sql = re.sub(r"^```sql\s*|^```\s*|```$", "",
                     response.text.strip(), flags=re.MULTILINE).strip()
        results, error = execute_sql(sql)

    if error:
        return {
            "sql": sql, "results": [], "insight": None,
            "error": f"SQL execution failed: {error}", "schema": schema
        }

    insight = generate_insight(question, sql, results)

    return {
        "sql":     sql,
        "results": results,
        "insight": insight,
        "error":   None,
        "schema":  schema,
    }


if __name__ == "__main__":
    # Quick test
    q = "Which region has the highest total revenue this year?"
    print(f"Question: {q}\n")
    out = answer_question(q)
    print("SQL:\n", out["sql"])
    print("\nResults (first 5):", out["results"][:5])
    print("\nInsight:\n", out["insight"])
