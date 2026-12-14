import sqlite3
from contextlib import closing
from datetime import date, timedelta

class Library:
    def __init__(self, path):
        self.path = path
        with closing(self.connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    copies INTEGER NOT NULL CHECK(copies > 0)
                );
                CREATE TABLE IF NOT EXISTS readers (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE
                );
                CREATE TABLE IF NOT EXISTS loans (
                    id INTEGER PRIMARY KEY,
                    book_id INTEGER NOT NULL REFERENCES books(id),
                    reader_id INTEGER NOT NULL REFERENCES readers(id),
                    issued TEXT NOT NULL,
                    due TEXT NOT NULL,
                    returned TEXT
                );
            """)

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def add_book(self, title, author, copies):
        if not title.strip() or not author.strip():
            raise ValueError("Title and author are required")
        if copies < 1:
            raise ValueError("Copies must be positive")
        with closing(self.connect()) as db, db:
            cursor = db.execute(
                "INSERT INTO books(title, author, copies) VALUES (?, ?, ?)",
                (title.strip(), author.strip(), copies),
            )
            return cursor.lastrowid

    def add_reader(self, name):
        if not name.strip():
            raise ValueError("Reader name is required")
        with closing(self.connect()) as db, db:
            cursor = db.execute(
                "INSERT INTO readers(name) VALUES (?)", (name.strip(),)
            )
            return cursor.lastrowid

    def catalog(self, query=""):
        pattern = "%" + query + "%"
        with closing(self.connect()) as db:
            return db.execute("""
                SELECT b.id, b.title, b.author, b.copies,
                    b.copies - COUNT(l.id) AS available
                FROM books b LEFT JOIN loans l
                    ON l.book_id = b.id AND l.returned IS NULL
                WHERE b.title LIKE ? OR b.author LIKE ?
                GROUP BY b.id ORDER BY b.title
            """, (pattern, pattern)).fetchall()

    def readers(self):
        with closing(self.connect()) as db:
            return db.execute(
                "SELECT id, name FROM readers ORDER BY name"
            ).fetchall()

    def issue(self, book_id, reader_id, days=14):
        if not 1 <= days <= 90:
            raise ValueError("Loan duration must be 1-90 days")
        today = date.today()
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            book = db.execute(
                "SELECT copies FROM books WHERE id=?", (book_id,)
            ).fetchone()
            if book is None:
                raise ValueError("Unknown book")
            reader = db.execute(
                "SELECT id FROM readers WHERE id=?", (reader_id,)
            ).fetchone()
            if reader is None:
                raise ValueError("Unknown reader")
            active = db.execute(
                "SELECT COUNT(*) FROM loans WHERE book_id=? AND returned IS NULL",
                (book_id,),
            ).fetchone()[0]
            if active >= book["copies"]:
                raise ValueError("No available copies")
            duplicate = db.execute(
                """SELECT id FROM loans WHERE book_id=? AND reader_id=?
                   AND returned IS NULL""", (book_id, reader_id)
            ).fetchone()
            if duplicate:
                raise ValueError("Reader already has this book")
            cursor = db.execute(
                """INSERT INTO loans(book_id, reader_id, issued, due)
                   VALUES (?, ?, ?, ?)""",
                (book_id, reader_id, today.isoformat(),
                 (today + timedelta(days=days)).isoformat()),
            )
            return cursor.lastrowid

    def return_book(self, loan_id):
        with closing(self.connect()) as db, db:
            cursor = db.execute(
                "UPDATE loans SET returned=? WHERE id=? AND returned IS NULL",
                (date.today().isoformat(), loan_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Active loan not found")

    def loans(self, overdue=False, history=False):
        sql = """
            SELECT l.id, b.title, r.name, l.issued, l.due, l.returned
            FROM loans l JOIN books b ON b.id=l.book_id
            JOIN readers r ON r.id=l.reader_id WHERE 1=1
        """
        params = []
        if not history or overdue:
            sql += " AND l.returned IS NULL"
        if overdue:
            sql += " AND l.due < ?"
            params.append(date.today().isoformat())
        with closing(self.connect()) as db:
            return db.execute(sql + " ORDER BY l.due", params).fetchall()

    def statistics(self):
        with closing(self.connect()) as db:
            books = db.execute("SELECT COUNT(*), COALESCE(SUM(copies),0) FROM books").fetchone()
            readers = db.execute("SELECT COUNT(*) FROM readers").fetchone()[0]
            active = db.execute("SELECT COUNT(*) FROM loans WHERE returned IS NULL").fetchone()[0]
            overdue = db.execute(
                "SELECT COUNT(*) FROM loans WHERE returned IS NULL AND due < ?",
                (date.today().isoformat(),),
            ).fetchone()[0]
            return {
                "titles": books[0],
                "copies": books[1],
                "readers": readers,
                "active_loans": active,
                "available_copies": books[1] - active,
                "overdue_loans": overdue,
            }
