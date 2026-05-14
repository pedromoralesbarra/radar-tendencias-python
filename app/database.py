import sqlite3
from collections.abc import Generator
from pathlib import Path

from app.config import settings


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or settings.db_path
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_path: Path | None = None) -> None:
    with get_connection(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS research_runs (
                id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                days INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                sources_json TEXT NOT NULL,
                report_markdown TEXT NOT NULL,
                report_path TEXT
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                source TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                summary TEXT NOT NULL,
                author TEXT NOT NULL,
                published_at TEXT,
                engagement INTEGER NOT NULL,
                score REAL NOT NULL,
                metadata_json TEXT NOT NULL,
                FOREIGN KEY(run_id) REFERENCES research_runs(id) ON DELETE CASCADE
            )
            """
        )
        connection.commit()


def get_db() -> Generator[sqlite3.Connection]:
    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()
