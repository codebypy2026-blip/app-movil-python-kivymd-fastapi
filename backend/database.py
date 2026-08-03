import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).with_name("app.db")


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize() -> None:
    from backend.security import hash_password

    with connect() as database:
        database.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                city TEXT NOT NULL,
                country TEXT NOT NULL,
                timezone TEXT NOT NULL
            )
            """
        )
        database.execute(
            """
            INSERT OR IGNORE INTO users
                (name, email, password_hash, city, country, timezone)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("Usuario Demo", "demo@example.com", hash_password("demo1234"), "Tbilisi", "Georgia", "Asia/Tbilisi"),
        )
