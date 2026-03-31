# 🤖 AI-Powered Data Analyst (RAG + SQL)

> A GenAI assistant that enables non-technical users to query structured databases using plain English. Combines a RAG architecture with SQL generation and prescriptive insight generation.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-orange?logo=google)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red?logo=streamlit)

---

## 💡 How It Works (Architecture)

```
User Question (natural language)
        │
        ▼
  Schema Extraction          ← "Retrieval" step: DB schema is the context
  (RAG Context)
        │
        ▼
  SQL Generation             ← Gemini translates question + schema → SQL
  (Gemini LLM)
        │
        ▼
  SQL Execution              ← Query runs against SQLite database
  (SQLite)
        │
        ▼
  Insight Generation         ← Gemini interprets results → business insight
  (Gemini LLM)
        │
        ▼
  Response to User
  (SQL + Table + Insight)
```

---

## 🗂 Project Structure

```
ai-data-analyst/
├── data/
│   ├── setup_db.py         # Creates SQLite DB with sample business data
│   └── business.db         # Generated database (customers, products, sales, employees)
├── rag/
│   └── rag_engine.py       # Core: schema extraction, SQL gen, execution, insight gen
├── api/
│   └── main.py             # FastAPI REST endpoints
├── frontend/
│   └── app.py              # Streamlit chat interface
├── .env.example            # API key template
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone and install
```bash
git clone https://github.com/YOUR_USERNAME/ai-data-analyst.git
cd ai-data-analyst
pip install -r requirements.txt
```

### 2. Set up your Gemini API key
```bash
cp .env.example .env
# Edit .env and add your key from https://aistudio.google.com/app/apikey
```

### 3. Create the database
```bash
python data/setup_db.py
```

### 4. Launch the Streamlit app
```bash
streamlit run frontend/app.py
```

### 5. (Optional) Run the FastAPI backend
```bash
uvicorn api.main:app --reload
# API docs at http://localhost:8000/docs
```

---

## 🗃 Sample Database

The database contains 4 tables simulating a B2B sales company:

| Table | Rows | Description |
|-------|------|-------------|
| `customers` | 300 | Customer info with region and segment |
| `products` | 50 | Products with category, price, stock |
| `sales` | 2,000 | Sales transactions with revenue and profit |
| `employees` | 50 | Employee records with department and salary |

---

## 💬 Example Queries

| Natural Language Question | What it does |
|--------------------------|-------------|
| *Which region has the highest revenue?* | Aggregates sales by region |
| *Top 5 products by quantity sold?* | Ranks products by volume |
| *Show monthly revenue trend for 2024* | Time-series aggregation |
| *Which customer segment is most profitable?* | Segment-level profit analysis |
| *Average order value by region?* | Per-customer revenue analysis |
| *How many employees are in Marketing?* | Cross-table HR query |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/schema` | View database schema |
| POST | `/query` | Submit a natural language question |
| GET | `/sample-questions` | Get example questions |

**Example request:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Which region has the highest total revenue?"}'
```

---

## 🛠 Tech Stack

| Tool | Role |
|------|------|
| Google Gemini 1.5 Flash | SQL generation + insight generation |
| SQLite | Structured data storage |
| Python / Pandas | DB setup + data manipulation |
| FastAPI | REST API backend |
| Streamlit | Chat-style frontend |
| Plotly | Auto-generated charts from results |

---

## ✨ Key Features

- **RAG Architecture** — DB schema is dynamically extracted and injected as context for the LLM
- **SQL Auto-Retry** — If generated SQL fails, the engine retries with error context
- **Prescriptive Insights** — Not just data, but what it means and what to do about it
- **Auto-Visualization** — Bar charts auto-generated from query results when applicable
- **REST API** — Full FastAPI backend for integration into other tools

---

*Built as part of the Data Analytics Portfolio — Anurag Tripathi, HBTU*
