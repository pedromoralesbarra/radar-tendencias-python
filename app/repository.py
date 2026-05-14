import json
import sqlite3
from datetime import datetime

from app.schemas import ResearchRun, Signal, SourceStatus, StoredRun


class RunNotFoundError(Exception):
    pass


def save_run(
    connection: sqlite3.Connection,
    run: ResearchRun,
    report_markdown: str,
) -> None:
    connection.execute(
        """
        INSERT INTO research_runs (
            id, topic, days, created_at, sources_json, report_markdown, report_path
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run.id,
            run.topic,
            run.days,
            run.created_at.isoformat(),
            json.dumps([source.model_dump() for source in run.sources], ensure_ascii=False),
            report_markdown,
            run.report_path,
        ),
    )

    for signal in run.top_signals:
        connection.execute(
            """
            INSERT INTO signals (
                run_id, source, title, url, summary, author,
                published_at, engagement, score, metadata_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run.id,
                signal.source,
                signal.title,
                str(signal.url),
                signal.summary,
                signal.author,
                signal.published_at.isoformat() if signal.published_at else None,
                signal.engagement,
                signal.score,
                json.dumps(signal.metadata, ensure_ascii=False),
            ),
        )

    connection.commit()


def list_runs(connection: sqlite3.Connection) -> list[StoredRun]:
    rows = connection.execute(
        """
        SELECT r.id, r.topic, r.days, r.created_at, COUNT(s.id) AS total_signals
        FROM research_runs r
        LEFT JOIN signals s ON s.run_id = r.id
        GROUP BY r.id
        ORDER BY r.created_at DESC
        """
    ).fetchall()

    return [
        StoredRun(
            id=row["id"],
            topic=row["topic"],
            days=row["days"],
            created_at=datetime.fromisoformat(row["created_at"]),
            total_signals=row["total_signals"],
        )
        for row in rows
    ]


def get_run(connection: sqlite3.Connection, run_id: str) -> ResearchRun:
    row = connection.execute(
        "SELECT * FROM research_runs WHERE id = ?",
        (run_id,),
    ).fetchone()

    if row is None:
        raise RunNotFoundError

    signal_rows = connection.execute(
        """
        SELECT * FROM signals
        WHERE run_id = ?
        ORDER BY score DESC, engagement DESC
        """,
        (run_id,),
    ).fetchall()

    signals = [
        Signal(
            source=signal_row["source"],
            title=signal_row["title"],
            url=signal_row["url"],
            summary=signal_row["summary"],
            author=signal_row["author"],
            published_at=(
                datetime.fromisoformat(signal_row["published_at"])
                if signal_row["published_at"]
                else None
            ),
            engagement=signal_row["engagement"],
            score=signal_row["score"],
            metadata=json.loads(signal_row["metadata_json"]),
        )
        for signal_row in signal_rows
    ]

    return ResearchRun(
        id=row["id"],
        topic=row["topic"],
        days=row["days"],
        created_at=datetime.fromisoformat(row["created_at"]),
        total_signals=len(signals),
        sources=[SourceStatus(**item) for item in json.loads(row["sources_json"])],
        top_signals=signals,
        report_path=row["report_path"],
    )


def get_report(connection: sqlite3.Connection, run_id: str) -> str:
    row = connection.execute(
        "SELECT report_markdown FROM research_runs WHERE id = ?",
        (run_id,),
    ).fetchone()

    if row is None:
        raise RunNotFoundError

    return str(row["report_markdown"])
