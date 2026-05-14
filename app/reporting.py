from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from re import sub

from app.config import settings
from app.schemas import ResearchRun, Signal


def build_markdown_report(run: ResearchRun) -> str:
    source_counts = Counter(signal.source for signal in run.top_signals)
    top_sources = ", ".join(
        f"{source}: {count}" for source, count in source_counts.most_common()
    ) or "sin resultados"

    lines = [
        f"# Radar de tendencias: {run.topic}",
        "",
        f"- Fecha: {run.created_at.strftime('%Y-%m-%d %H:%M UTC')}",
        f"- Ventana analizada: ultimos {run.days} dias",
        f"- Senales encontradas: {run.total_signals}",
        f"- Fuentes con resultados: {top_sources}",
        "",
        "## Resumen ejecutivo",
        "",
        _executive_summary(run.top_signals),
        "",
        "## Top senales",
        "",
    ]

    for index, signal in enumerate(run.top_signals[:10], start=1):
        date = signal.published_at.date().isoformat() if signal.published_at else "sin fecha"
        lines.extend(
            [
                f"### {index}. {signal.title}",
                "",
                f"- Fuente: {signal.source}",
                f"- Fecha: {date}",
                f"- Engagement: {signal.engagement}",
                f"- Score: {signal.score}",
                f"- URL: {signal.url}",
                f"- Resumen: {_shorten(signal.summary) or 'Sin resumen disponible.'}",
                "",
            ]
        )

    lines.extend(
        [
            "## Lectura tecnica",
            "",
            "- El score combina relevancia de texto, engagement, recencia y peso de fuente.",
            "- Los datos se guardan en SQLite para auditoria y consultas posteriores.",
            "- El reporte es Markdown para poder compartirlo en GitHub, Notion o correo.",
        ]
    )

    return "\n".join(lines)


def save_report(run: ResearchRun, markdown: str) -> str:
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    slug = sub(r"[^a-z0-9]+", "-", run.topic.lower()).strip("-") or "research"
    path = settings.reports_dir / f"{datetime.now(UTC).strftime('%Y%m%d-%H%M%S')}-{slug}.md"
    path.write_text(markdown, encoding="utf-8")
    return str(path)


def _executive_summary(signals: list[Signal]) -> str:
    if not signals:
        return "No se encontraron senales suficientes para generar un resumen."

    strongest = signals[0]
    source_mix = Counter(signal.source for signal in signals)
    active_sources = ", ".join(source_mix.keys())

    return (
        f"La senal mas fuerte viene de {strongest.source}: "
        f"'{strongest.title}', con score {strongest.score} y engagement "
        f"{strongest.engagement}. La busqueda encontro actividad en {active_sources}. "
        "Para una decision real conviene revisar las URLs principales y repetir "
        "la investigacion con terminos relacionados."
    )


def _shorten(value: str, limit: int = 240) -> str:
    text = " ".join(value.split())

    if len(text) <= limit:
        return text

    return f"{text[: limit - 3]}..."
