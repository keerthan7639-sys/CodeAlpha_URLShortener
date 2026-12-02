
from flask import Flask, render_template, request, redirect
import sqlite3
import random
import string

app = Flask(__name__)


# 1. Create Database
def create_db():
    conn = sqlite3.connect("database.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT,
            short_code TEXT UNIQUE,
            click_count INTEGER DEFAULT 0
        )
    """)

    columns = [
        row[1] for row in conn.execute(
            "PRAGMA table_info(urls)"
        ).fetchall()
    ]

    if "click_count" not in columns:
        conn.execute(
            "ALTER TABLE urls ADD COLUMN click_count INTEGER DEFAULT 0"
        )

    conn.commit()
    conn.close()


# 2. Home Page
@app.route("/", methods=["GET", "POST"])
def home():
    short_url = ""

    if request.method == "POST":
        original_url = request.form["url"]

        code = ''.join(
            random.choices(
                string.ascii_letters + string.digits,
                k=6
            )
        )

        conn = sqlite3.connect("database.db")

        conn.execute(
            "INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
            (original_url, code)
        )

        conn.commit()
        conn.close()

        short_url = request.host_url + code

    return render_template("index.html", short_url=short_url)


# 3. URL History
@app.route("/history")
def history():
    conn = sqlite3.connect("database.db")

    records = conn.execute("""
        SELECT original_url, short_code, click_count
        FROM urls
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template("history.html", records=records)


# 4. Redirect Short URL
@app.route("/<code>")
def redirect_url(code):
    conn = sqlite3.connect("database.db")

    result = conn.execute(
        "SELECT original_url FROM urls WHERE short_code = ?",
        (code,)
    ).fetchone()

    if result:
        conn.execute(
            "UPDATE urls SET click_count = click_count + 1 WHERE short_code = ?",
            (code,)
        )
        conn.commit()

    conn.close()

    if result:
        return redirect(result[0])

    return "URL not found", 404


# 5. Delete URL
@app.route("/delete/<code>")
def delete_url(code):
    conn = sqlite3.connect("database.db")

    conn.execute(
        "DELETE FROM urls WHERE short_code = ?",
        (code,)
    )

    conn.commit()
    conn.close()

    return redirect("/history")


# 6. Run Application
if __name__ == "__main__":
    create_db()
    app.run(debug=True)
