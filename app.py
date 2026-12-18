from datetime import datetime
import sqlite3
from flask import Flask, render_template
import requests

app = Flask(__name__)
DB_NAME = "quotes.db"
API_URL = "https://dummyjson.com/quotes/random"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT UNIQUE NOT NULL,
                author TEXT NOT NULL,
                fetched_at TEXT NOT NULL
            )
        """)


@app.route("/")
def index():
    current_quote = None
    error_message = None

    try:
        response = requests.get(API_URL, timeout=5)
        response.raise_for_status()
        data = response.json()

        quote_text = data.get("quote", "").strip()
        quote_author = data.get("author", "Unknown").strip()
        fetched_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if quote_text:
            current_quote = {"text": quote_text, "author": quote_author}
            with sqlite3.connect(DB_NAME) as conn:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO history (text, author, fetched_at)
                    VALUES (?, ?, ?)
                """,
                    (quote_text, quote_author, fetched_at),
                )

    except requests.RequestException:
        error_message = (
            "Could not fetch a new quote right now. Showing saved history."
        )

    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        history = conn.execute("""
            SELECT text, author, fetched_at 
            FROM history 
            ORDER BY id DESC 
            LIMIT 10
        """).fetchall()

    return render_template(
        "index.html",
        current_quote=current_quote,
        history=history,
        error_message=error_message,
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)