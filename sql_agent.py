import os
import pandas as pd
import sqlite3
import mysql.connector
import psycopg2
from dotenv import load_dotenv
from groq import Groq  # Using Groq SDK for natural language to SQL conversion

#Load environment variables and initialize Groq client
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))
api_key = os.getenv("GROQ_API_KEY") # API key stored in .env file

if not api_key:
    raise ValueError(
        "GROQ API KEY not found! Make sure your .env file exists and contains your key."
    )

client = Groq(api_key=api_key)


# Fetch database schema 
def get_schema(db_type: str, connection_params: dict) -> str:

    """
    Retrieve the schema of a given database.

    Args:
        db_type (str): Type of database ("sqlite", "mysql", "postgresql").
        connection_params (dict): Connection details (db_path, host, user, password, database).

    Returns:
        str: Schema description including table names and column names.
    """
    schema_text = ""

    if db_type == "sqlite":
        # Connect to SQLite database and fetch table + column details
        conn = sqlite3.connect(connection_params["db_path"])
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        for table_name in tables:
            table_name = table_name[0]
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            col_names = [col[1] for col in columns]
            schema_text += f"Table {table_name} with columns: {', '.join(col_names)}\n"
        conn.close()

    elif db_type == "mysql":
        # Connect to MySQL and retrieve schema info
        conn = mysql.connector.connect(
            host=connection_params["host"],
            user=connection_params["user"],
            password=connection_params["password"],
            database=connection_params["database"],
        )
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        for table in tables:
            table_name = table[0]
            cursor.execute(f"DESCRIBE {table_name};")
            columns = cursor.fetchall()
            col_names = [col[0] for col in columns]
            schema_text += f"Table {table_name} with columns: {', '.join(col_names)}\n"
        conn.close()

    elif db_type == "postgresql":
        # Connect to PostgreSQL and get schema details
        conn = psycopg2.connect(
            host=connection_params["host"],
            user=connection_params["user"],
            password=connection_params["password"],
            database=connection_params["database"],
        )
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = 'public';
        """
        )
        tables = cursor.fetchall()
        for table in tables:
            table_name = table[0]
            cursor.execute(
                f"""
                SELECT column_name FROM information_schema.columns
                WHERE table_name = '{table_name}';
            """
            )
            columns = cursor.fetchall()
            col_names = [col[0] for col in columns]
            schema_text += f"Table {table_name} with columns: {', '.join(col_names)}\n"
        conn.close()

    return schema_text


# ---------------------------------------------------------------------------
# Generate SQL query from natural language
# ---------------------------------------------------------------------------
def generate_sql(question: str, db_type: str, connection_params: dict) -> str:
    schema = get_schema(db_type, connection_params)
    prompt = f"""
You are an AI that converts natural language into SQL queries.

Database schema:
{schema}

Convert the following question into SQL:
{question}
"""
# Call Groq API
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are an AI that converts natural language into SQL queries."},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
    )

    sql_query = response.choices[0].message.content.strip()
    # Remove markdown code blocks and any text after the query
    lines = sql_query.splitlines()
    clean_query = []
    in_code_block = False
    for line in lines:
        line = line.strip()
        if line.startswith("```sql"):
            in_code_block = True
            continue
        elif line.startswith("```"):
            in_code_block = False
            break
        elif in_code_block and line:
            clean_query.append(line)
    
    # Join lines and ensure proper SQL formatting
    sql_query = " ".join(clean_query).strip()
    if sql_query and not sql_query.endswith(";"):
        sql_query += ";"
    
    return sql_query

# Execute SQL query and return results
def run_query(sql_query: str, db_type: str, connection_params: dict) -> pd.DataFrame:
    try:
        if db_type == "sqlite":
            conn = sqlite3.connect(connection_params["db_path"])
            df = pd.read_sql_query(sql_query, conn)
            conn.close()

        elif db_type == "mysql":
            conn = mysql.connector.connect(
                host=connection_params["host"],
                user=connection_params["user"],
                password=connection_params["password"],
                database=connection_params["database"],
            )
            df = pd.read_sql(sql_query, conn)
            conn.close()

        elif db_type == "postgresql":
            conn = psycopg2.connect(
                host=connection_params["host"],
                user=connection_params["user"],
                password=connection_params["password"],
                database=connection_params["database"],
            )
            df = pd.read_sql_query(sql_query, conn)
            conn.close()
    except Exception as e:
         # Return error message in DataFrame for debugging
        df = pd.DataFrame({"Error": [str(e)]})
    return df


# Main Helper function 
def ask_database(question: str, db_type: str, connection_params: dict):
    """
    High-level function to ask a natural language question to a database.

    Args:
        question (str): Natural language query.
        db_type (str): Database type.
        connection_params (dict): Connection details.

    Returns:
        tuple: (Generated SQL query, Query results as DataFrame)
    """
    sql_query = generate_sql(question, db_type, connection_params)
    print(f"[DEBUG] SQL Generated: {sql_query}")   # Debugging log
    result = run_query(sql_query, db_type, connection_params)
    return sql_query, result
