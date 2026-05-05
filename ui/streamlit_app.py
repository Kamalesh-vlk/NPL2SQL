# ui/streamlit_app.py

"""
Streamlit frontend.

WHY THIS FILE IS USED:
- Gives a simple UI for asking natural language questions.
- Shows generated SQL and query result.
"""

import requests
import streamlit as st
import pandas as pd


# FastAPI endpoint URL
API_URL = "http://127.0.0.1:8000/ask"


st.set_page_config(
    page_title="Text-to-SQL RAG",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Local Text-to-SQL RAG")

st.write(
    "Ask a natural language question. "
    "The system will generate SQL and run it on SQLite."
)

question = st.text_input(
    "Enter your question:",
    placeholder="Example: Which products generate the highest sales?"
)

if st.button("Generate SQL"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Generating SQL and running query..."):
            response = requests.post(
                API_URL,
                json={"question": question}
            )

        if response.status_code != 200:
            st.error("API error. Make sure FastAPI is running.")
        else:
            result = response.json()

            st.subheader("Generated SQL")
            st.code(result["sql"], language="sql")

            if result["success"]:
                st.subheader("Query Result")

                data = result["data"]

                if data:
                    df = pd.DataFrame(data)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("Query executed successfully, but no rows returned.")
            else:
                st.error(result["error"])