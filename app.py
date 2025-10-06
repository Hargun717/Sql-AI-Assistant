import streamlit as st
import pandas as pd
from sql_agent import ask_database
import tempfile
import os

st.set_page_config(page_title="SQL AI Assistant", layout="wide")

st.title("💡 SQL AI Assistant")
st.write("Ask questions in natural language and get answers from your database.")

# --- Sidebar for DB config ---
st.sidebar.header("Database Configuration")

db_type = st.sidebar.selectbox("Select Database Type", ["sqlite", "mysql", "postgresql"])

connection_params = {}

if db_type == "sqlite":
    uploaded_file = st.sidebar.file_uploader("Upload SQLite DB file", type=["db", "sqlite"])
    if uploaded_file:
        # Save uploaded file temporarily
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, uploaded_file.name)
        with open(db_path, "wb") as f:
            f.write(uploaded_file.read())
        connection_params["db_path"] = db_path

elif db_type == "mysql":
    connection_params["host"] = st.sidebar.text_input("Host", "localhost")
    connection_params["user"] = st.sidebar.text_input("User", "root")
    connection_params["password"] = st.sidebar.text_input("Password", type="password")
    connection_params["database"] = st.sidebar.text_input("Database", "test_db")

elif db_type == "postgresql":
    connection_params["host"] = st.sidebar.text_input("Host", "localhost")
    connection_params["user"] = st.sidebar.text_input("User", "postgres")
    connection_params["password"] = st.sidebar.text_input("Password", type="password")
    connection_params["database"] = st.sidebar.text_input("Database", "test_db")

# --- User Input ---
st.subheader("Ask your database 📊")
question = st.text_area("Enter your question in natural language:", height=100)

if st.button("Run Query"):
    if question.strip() == "":
        st.warning("⚠️ Please enter a question.")
    elif db_type == "sqlite" and "db_path" not in connection_params:
        st.warning("⚠️ Please upload a SQLite database file.")
    else:
        with st.spinner("Generating SQL query and fetching results..."):
            try:
                sql_query, result = ask_database(question, db_type, connection_params)

                st.success("✅ SQL Query Generated:")
                # st.code(sql_query, language="sql")
                st.text_area(
                label="Generated SQL Query",
                value=sql_query,
                height=200,          # Increase height for readability
                max_chars=None,      # No limit
                key="sql_query_box"  # Optional key
)

                if isinstance(result, pd.DataFrame) and not result.empty:
                    st.write("### Query Results")
                    st.dataframe(result)
                else:
                    st.warning("⚠️ No results found or error in query execution.")

            except Exception as e:
                st.error(f"❌ An error occurred: {e}")
