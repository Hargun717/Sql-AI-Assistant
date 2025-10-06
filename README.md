# 💡 SQL AI Assistant

An interactive **Streamlit app** that allows users to ask questions in **natural language** and get answers directly from their database.
The app automatically converts your question into a valid **SQL query** using an AI model and runs it on your chosen database.

---

## 🚀 Features

* Supports **SQLite**, **MySQL**, and **PostgreSQL** databases
* Converts natural language into SQL queries using **Groq LLM**
* Interactive **Streamlit interface** for asking questions and viewing results
* Displays both the **generated SQL query** and the **query results** in a clean UI

---

## 🛠️ Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/sql-ai-assistant.git
cd sql-ai-assistant
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # On macOS/Linux
venv\Scripts\activate      # On Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory and add your **Groq API key**:

```
GROQ_API_KEY=your_api_key_here
```

---

## ▶️ Running the App

```bash
streamlit run app.py
```

Once the app starts, open the provided local URL in your browser (usually `http://localhost:8501`).

---

## 📂 Project Structure

```
.
├── app.py           # Streamlit frontend
├── sql_agent.py     # Backend logic: schema extraction, SQL generation, query execution
├── requirements.txt # Dependencies
├── .env.example     # Example environment variables
└── README.md        # Project documentation
```

---

## ⚙️ Usage

1. Select your **database type** in the sidebar (SQLite, MySQL, or PostgreSQL).
2. Provide database connection details:

   * SQLite → upload a `.db` file
   * MySQL/PostgreSQL → enter host, user, password, and database name
3. Enter a question in natural language (e.g., *"Show me all employees hired after 2020"*)
4. Click **Run Query** → the app will:

   * Generate the SQL query
   * Display the SQL query in a text box
   * Show results in a table if available

---

## ✅ Example Queries

* *"List all customers from Canada"*
* *"What is the total sales for 2023?"*
* *"Show me the top 5 products by revenue"*

---

## ⚡ Requirements

* Python 3.8+
* Streamlit
* Pandas
* MySQL connector
* Psycopg2 (for PostgreSQL)
* Groq Python SDK
* python-dotenv

(See `requirements.txt` for the full list)

---

## 📌 Notes

* Make sure your database is accessible from your machine.
* For MySQL/PostgreSQL, ensure the user has read permissions.
* AI-generated queries may sometimes need manual adjustments.

---

## 🤝 Contributing

Pull requests are welcome! If you’d like to improve the project, fork the repo and submit a PR.

---

## 📜 License

This project is licensed under the MIT License.
