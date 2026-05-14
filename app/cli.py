import argparse
import asyncio

from app.database import get_connection, init_db
from app.repository import save_run
from app.researcher import run_research
from app.schemas import ResearchRequest


def main() -> None:
    parser = argparse.ArgumentParser(description="Investiga tendencias recientes.")
    parser.add_argument("topic", help="Tema a investigar")
    parser.add_argument("--days", type=int, default=30, help="Ventana en dias")
    parser.add_argument(
        "--limit-per-source",
        type=int,
        default=8,
        help="Resultados por fuente",
    )
    parser.add_argument(
        "--sources",
        nargs="*",
        choices=["hackernews", "github", "reddit"],
        help="Fuentes a consultar",
    )
    args = parser.parse_args()

    request = ResearchRequest(
        topic=args.topic,
        days=args.days,
        limit_per_source=args.limit_per_source,
        sources=args.sources,
    )
    init_db()
    run, markdown = asyncio.run(run_research(request))

    with get_connection() as connection:
        save_run(connection, run, markdown)

    print(f"Investigacion creada: {run.id}")
    print(f"Senales encontradas: {run.total_signals}")
    print(f"Reporte: {run.report_path}")
    print()
    print(markdown)


if __name__ == "__main__":
    main()
