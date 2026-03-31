"""
app.py
Streamlit frontend for the AI-Powered Data Analyst.
Can run standalone (calls rag_engine directly) or against the FastAPI backend.

Run: streamlit run frontend/app.py
"""

import streamlit as st
import pandas as pd
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from rag.rag_engine import answer_question, get_schema

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="🤖",
    layout="wide",
)

# ── Header ─────────────────────────────────────────────────────────────────────
st.title("🤖 AI-Powered Data Analyst")
st.caption("Ask business questions in plain English · RAG + SQL · Powered by Gemini")
st.divider()

# ── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("📋 Database Schema")
    with st.expander("View Schema", expanded=False):
        st.code(get_schema(), language="sql")

    st.header("💡 Sample Questions")
    samples = [
        "Which region has the highest total revenue?",
        "Top 5 best-selling products by quantity?",
        "Show monthly revenue trend for 2024",
        "Which customer segment generates the most profit?",
        "Average order value by region?",
        "Which product category has the lowest margin?",
    ]
    for s in samples:
        if st.button(s, key=s, use_container_width=True):
            st.session_state["prefill"] = s

# ── Chat history ───────────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []

# ── Input box ─────────────────────────────────────────────────────────────────
prefill = st.session_state.pop("prefill", "")
question = st.chat_input("Ask a business question…", key="main_input")

if not question and prefill:
    question = prefill

# ── Process question ───────────────────────────────────────────────────────────
if question:
    st.session_state.history.append({"role": "user", "content": question})

    with st.spinner("🔍 Generating SQL and analyzing data…"):
        result = answer_question(question)

    response = {
        "role":    "assistant",
        "content": result["insight"] or result["error"],
        "sql":     result["sql"],
        "results": result["results"],
        "error":   result["error"],
    }
    st.session_state.history.append(response)

# ── Render conversation ────────────────────────────────────────────────────────
for msg in st.session_state.history:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.write(msg["content"])

    else:
        with st.chat_message("assistant", avatar="🤖"):
            if msg.get("error"):
                st.error(f"❌ Error: {msg['error']}")
            else:
                # Insight
                st.markdown(msg["content"])

                # SQL expander
                with st.expander("📄 View Generated SQL", expanded=False):
                    st.code(msg["sql"], language="sql")

                # Results table
                if msg.get("results"):
                    df = pd.DataFrame(msg["results"])
                    with st.expander(f"📊 View Data ({len(df)} rows)", expanded=True):
                        st.dataframe(df, use_container_width=True, hide_index=True)

                        # Auto-chart if numeric columns exist
                        num_cols = df.select_dtypes(include="number").columns.tolist()
                        str_cols = df.select_dtypes(include="object").columns.tolist()
                        if num_cols and str_cols and len(df) <= 30:
                            import plotly.express as px
                            x_col = str_cols[0]
                            y_col = num_cols[0]
                            if len(df[x_col].unique()) <= 20:
                                fig = px.bar(df, x=x_col, y=y_col,
                                             title=f"{y_col} by {x_col}",
                                             color=y_col,
                                             color_continuous_scale="Blues")
                                fig.update_layout(coloraxis_showscale=False)
                                st.plotly_chart(fig, use_container_width=True)

# ── Empty state ────────────────────────────────────────────────────────────────
if not st.session_state.history:
    st.info("👆 Type a question above or click a sample question from the sidebar to get started.")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**📝 Natural Language Input**")
        st.write("Ask questions like you'd ask a human analyst")
    with col2:
        st.markdown("**⚡ Instant SQL Generation**")
        st.write("Gemini translates your question to SQL automatically")
    with col3:
        st.markdown("**🎯 Prescriptive Insights**")
        st.write("Get data + business recommendations, not just numbers")
