import asyncio
from datetime import UTC, datetime
from uuid import uuid4

import httpx

from app.reporting import build_markdown_report, save_report
from app.schemas import ResearchRequest, ResearchRun, Signal, SourceName, SourceStatus
from app.scoring import score_signals
from app.sources import SOURCE_REGISTRY


async def run_research(request: ResearchRequest) -> tuple[ResearchRun, str]:
    selected_sources = request.sources or list(SOURCE_REGISTRY.keys())
    timeout = httpx.Timeout(15)

    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        tasks = [
            _search_source(source_name, request.topic, request.days, request.limit_per_source, client)
            for source_name in selected_sources
        ]
        results = await asyncio.gather(*tasks)

    statuses: list[SourceStatus] = []
    raw_signals: list[Signal] = []

    for status, signals in results:
        statuses.append(status)
        raw_signals.extend(signals)

    scored_signals = score_signals(request.topic, raw_signals, request.days)

    run = ResearchRun(
        id=uuid4().hex[:12],
        topic=request.topic,
        days=request.days,
        created_at=datetime.now(UTC),
        total_signals=len(scored_signals),
        sources=statuses,
        top_signals=scored_signals,
        report_path=None,
    )
    markdown = build_markdown_report(run)
    report_path = save_report(run, markdown)
    run = run.model_copy(update={"report_path": report_path})

    return run, markdown


async def _search_source(
    source_name: SourceName,
    topic: str,
    days: int,
    limit: int,
    client: httpx.AsyncClient,
) -> tuple[SourceStatus, list[Signal]]:
    source_class = SOURCE_REGISTRY[source_name]
    source = source_class(client)

    try:
        signals = await source.search(topic, days, limit)
    except Exception as error:
        return (
            SourceStatus(
                source=source_name,
                ok=False,
                items=0,
                error=f"{type(error).__name__}: {error}",
            ),
            [],
        )

    return (
        SourceStatus(source=source_name, ok=True, items=len(signals)),
        signals,
    )
