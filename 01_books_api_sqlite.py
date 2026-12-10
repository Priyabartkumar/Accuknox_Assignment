"""
Question:
Fetch book records from the Open Library Search API, store them in SQLite,
and print the records saved locally.

Assumption:
- Well in the assignment there is no specify an API. This uses the public Open Library
  Search API: https://openlibrary.org/search.json
- Search results expose title, author_name, and first_publish_year.
"""

import sqlite3
import requests
from typing import Any

API_URL = "https://openlibrary.org/search.json"
DB_PATH = "books.db"
SEARCH_TERM = "python programming"
RESULT_LIMIT = 20


def create_table(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            publication_year INTEGER,
            source_key TEXT UNIQUE
        )
    """)
    conn.commit()


def fetch_books(query: str, limit: int = 20) -> list[dict[str, Any]]:
    response = requests.get(
        API_URL,
        params={"q": query, "limit": limit},
        timeout=20,
    )
    response.raise_for_status()
    payload = response.json()

    books = []
    for item in payload.get("docs", []):
        title = item.get("title")
        if not title:
            continue

        authors = item.get("author_name") or []
        year = item.get("first_publish_year")
        books.append({
            "title": title.strip(),
            "author": ", ".join(authors) if authors else "Unknown",
            "publication_year": year if isinstance(year, int) else None,
            "source_key": item.get("key"),
        })

    return books


def save_books(conn: sqlite3.Connection, books: list[dict[str, Any]]) -> None:
    conn.executemany("""
        INSERT INTO books (title, author, publication_year, source_key)
        VALUES (:title, :author, :publication_year, :source_key)
        ON CONFLICT(source_key) DO UPDATE SET
            title = excluded.title,
            author = excluded.author,
            publication_year = excluded.publication_year
    """, books)
    conn.commit()


def display_books(conn: sqlite3.Connection) -> None:
    rows = conn.execute("""
        SELECT title, author, publication_year
        FROM books
        ORDER BY title
    """).fetchall()

    print(f"\nBooks stored in database: {len(rows)}")
    for title, author, year in rows:
        print(f"- {title} | {author} | {year or 'Year not available'}")


def main() -> None:
    try:
        books = fetch_books(SEARCH_TERM, RESULT_LIMIT)
        with sqlite3.connect(DB_PATH) as conn:
            create_table(conn)
            save_books(conn, books)
            display_books(conn)
    except requests.RequestException as exc:
        print(f"API request failed: {exc}")
    except sqlite3.Error as exc:
        print(f"Database operation failed: {exc}")


if __name__ == "__main__":
    main()
