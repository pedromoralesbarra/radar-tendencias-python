from datetime import UTC, datetime

from app.reporting import build_markdown_report
from app.schemas import ResearchRun, Signal, SourceStatus


def test_build_markdown_report_contains_key_sections() -> None:
    run = ResearchRun(
        id="run1",
        topic="python jobs",
        days=30,
        created_at=datetime.now(UTC),
        total_signals=1,
        sources=[SourceStatus(source="hackernews", ok=True, items=1)],
        top_signals=[
            Signal(
                source="hackernews",
                title="Who is hiring Python",
                url="https://news.ycombinator.com/item?id=1",
                summary="Hiring thread",
                engagement=120,
                score=91.2,
            )
        ],
    )

    markdown = build_markdown_report(run)

    assert "# Radar de tendencias: python jobs" in markdown
    assert "## Resumen ejecutivo" in markdown
    assert "Who is hiring Python" in markdown
