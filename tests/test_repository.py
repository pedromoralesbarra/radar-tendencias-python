from datetime import UTC, datetime

from app.database import get_connection, init_db
from app.repository import get_report, get_run, list_runs, save_run
from app.schemas import ResearchRun, Signal, SourceStatus


def test_save_and_read_run(tmp_path) -> None:
    db_path = tmp_path / "radar.db"
    init_db(db_path)
    run = ResearchRun(
        id="abc123",
        topic="fastapi",
        days=30,
        created_at=datetime.now(UTC),
        total_signals=1,
        sources=[SourceStatus(source="github", ok=True, items=1)],
        top_signals=[
            Signal(
                source="github",
                title="fastapi/example",
                url="https://github.com/fastapi/example",
                summary="Example project",
                engagement=10,
                score=88.4,
            )
        ],
        report_path="reports/example.md",
    )

    with get_connection(db_path) as connection:
        save_run(connection, run, "# Report")
        runs = list_runs(connection)
        stored = get_run(connection, "abc123")
        report = get_report(connection, "abc123")

    assert len(runs) == 1
    assert stored.topic == "fastapi"
    assert stored.top_signals[0].score == 88.4
    assert report == "# Report"
