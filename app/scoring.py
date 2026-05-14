from datetime import UTC, datetime
from math import log1p

from app.schemas import Signal


SOURCE_WEIGHTS = {
    "github": 1.0,
    "hackernews": 0.9,
    "reddit": 0.8,
}


def score_signals(topic: str, signals: list[Signal], days: int) -> list[Signal]:
    if not signals:
        return []

    max_engagement = max(signal.engagement for signal in signals) or 1
    scored: list[Signal] = []

    for signal in signals:
        relevance = _relevance_score(topic, signal)
        engagement = log1p(signal.engagement) / log1p(max_engagement)
        recency = _recency_score(signal.published_at, days)
        source_weight = SOURCE_WEIGHTS.get(signal.source, 0.7)

        total = (
            relevance * 0.42
            + engagement * 0.30
            + recency * 0.20
            + source_weight * 0.08
        ) * 100

        scored.append(signal.model_copy(update={"score": round(total, 2)}))

    return sorted(scored, key=lambda item: item.score, reverse=True)


def _relevance_score(topic: str, signal: Signal) -> float:
    terms = [term.lower() for term in topic.split() if len(term) > 2]

    if not terms:
        return 0.4

    text = f"{signal.title} {signal.summary}".lower()
    matches = sum(1 for term in terms if term in text)
    return min(1.0, matches / len(terms))


def _recency_score(published_at: datetime | None, days: int) -> float:
    if published_at is None:
        return 0.4

    now = datetime.now(UTC)
    published = published_at if published_at.tzinfo else published_at.replace(tzinfo=UTC)
    age_days = max(0, (now - published).total_seconds() / 86400)
    return max(0.0, 1 - (age_days / max(days, 1)))
