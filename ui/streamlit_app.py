# ui/streamlit_app.py

import requests
import streamlit as st
import pandas as pd


API_URL = "http://127.0.0.1:8000/ask"


st.set_page_config(
    page_title="Text-to-SQL RAG",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Text-to-SQL RAG with Gemini")
st.write("Ask a natural language question and get intent, SQL, correction history, and result.")

question = st.text_input(
    "Enter your question:",
    placeholder="Example: Show top 5 customers who spent the most money"
)

if st.button("Generate SQL"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Generating SQL..."):
            response = requests.post(
                API_URL,
                json={"question": question}
            )

        if response.status_code != 200:
            st.error("API error. Make sure FastAPI is running.")
        else:
            result = response.json()

            st.subheader("Detected Intent")
            st.json(result["intent"])

            st.subheader("Original SQL")
            st.code(result["original_sql"], language="sql")

            if result["correction_history"]:
                st.subheader("Correction History")
                st.json(result["correction_history"])

            st.subheader("Final SQL")
            st.code(result["final_sql"], language="sql")

            if result["success"]:
                st.subheader("Query Result")

                if result["data"]:
                    df = pd.DataFrame(result["data"])
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("Query executed successfully, but no rows returned.")
            else:
                st.error(result["error"])