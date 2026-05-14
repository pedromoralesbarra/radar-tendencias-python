from datetime import UTC, datetime, timedelta

from app.schemas import Signal
from app.scoring import score_signals


def test_score_signals_prioritizes_relevant_engaged_recent_items() -> None:
    now = datetime.now(UTC)
    signals = [
        Signal(
            source="github",
            title="FastAPI inventory API",
            url="https://github.com/example/fastapi-inventory",
            summary="FastAPI backend with SQLite",
            published_at=now - timedelta(days=1),
            engagement=200,
        ),
        Signal(
            source="reddit",
            title="Random frontend question",
            url="https://reddit.com/r/example",
            summary="No backend topic here",
            published_at=now - timedelta(days=20),
            engagement=2,
        ),
    ]

    scored = score_signals("fastapi backend", signals, days=30)

    assert scored[0].title == "FastAPI inventory API"
    assert scored[0].score > scored[1].score
