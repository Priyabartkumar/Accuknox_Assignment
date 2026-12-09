"""
Question:
Import user records from a CSV file into SQLite.

Expected CSV headers: name,email
The script validates required fields and uses a transaction so a failed
import does not leave a partially imported batch.
"""

import csv
import sqlite3
import sys
from pathlib import Path


DB_PATH = "users.db"


def create_table(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)
    conn.commit()


def import_csv(csv_path: Path, conn: sqlite3.Connection) -> int:
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    imported = 0
    with csv_path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        required = {"name", "email"}
        headers = set(reader.fieldnames or [])
        if not required.issubset(headers):
            raise ValueError("CSV must contain the headers: name,email")

        rows = []
        for line_number, row in enumerate(reader, start=2):
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()

            if not name or not email:
                raise ValueError(f"Missing name or email on CSV line {line_number}")

            rows.append((name, email))

    # INSERT OR IGNORE avoids failing the full import on an already-known email.
    with conn:
        conn.executemany(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            rows,
        )
    imported = len(rows)
    return imported


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("users.csv")

    try:
        with sqlite3.connect(DB_PATH) as conn:
            create_table(conn)
            count = import_csv(csv_path, conn)
            total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]

        print(f"Rows read from CSV: {count}")
        print(f"Unique users currently in database: {total}")

    except (OSError, ValueError, sqlite3.Error) as exc:
        print(f"Import failed: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
