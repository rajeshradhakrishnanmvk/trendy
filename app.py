from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "books.db"

app = Flask(__name__)
app.config["TESTING"] = False


def get_db_path():
    return Path(app.config.get("DATABASE", DB_PATH))


def get_db_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            genre TEXT,
            year INTEGER,
            status TEXT NOT NULL DEFAULT 'unread',
            rating INTEGER,
            notes TEXT
        )
        """
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    conn = get_db_connection()

    if query:
        books = conn.execute(
            """
            SELECT * FROM books
            WHERE title LIKE ? OR author LIKE ? OR genre LIKE ?
            ORDER BY title COLLATE NOCASE
            """,
            (f"%{query}%", f"%{query}%", f"%{query}%"),
        ).fetchall()
    else:
        books = conn.execute(
            "SELECT * FROM books ORDER BY title COLLATE NOCASE"
        ).fetchall()

    stats = conn.execute(
        """
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN status = 'unread' THEN 1 ELSE 0 END) AS unread,
            SUM(CASE WHEN status = 'reading' THEN 1 ELSE 0 END) AS reading,
            SUM(CASE WHEN status = 'read' THEN 1 ELSE 0 END) AS read
        FROM books
        """
    ).fetchone()

    conn.close()
    return render_template("index.html", books=books, query=query, stats=stats)


@app.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        genre = request.form.get("genre", "").strip()
        year = request.form.get("year", "").strip()
        status = request.form.get("status", "unread")
        rating = request.form.get("rating", "").strip()
        notes = request.form.get("notes", "").strip()

        conn = get_db_connection()
        conn.execute(
            """
            INSERT INTO books (title, author, genre, year, status, rating, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                author,
                genre or None,
                int(year) if year else None,
                status,
                int(rating) if rating else None,
                notes or None,
            ),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    return render_template("form.html", book=None, action="Add")


@app.route("/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    conn = get_db_connection()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()

    if book is None:
        conn.close()
        return "Book not found", 404

    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        genre = request.form.get("genre", "").strip()
        year = request.form.get("year", "").strip()
        status = request.form.get("status", "unread")
        rating = request.form.get("rating", "").strip()
        notes = request.form.get("notes", "").strip()

        conn.execute(
            """
            UPDATE books
            SET title = ?, author = ?, genre = ?, year = ?, status = ?, rating = ?, notes = ?
            WHERE id = ?
            """,
            (
                title,
                author,
                genre or None,
                int(year) if year else None,
                status,
                int(rating) if rating else None,
                notes or None,
                book_id,
            ),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    conn.close()
    return render_template("form.html", book=book, action="Edit")


@app.route("/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


init_db()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=7000)
