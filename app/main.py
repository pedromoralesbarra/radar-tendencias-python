from contextlib import asynccontextmanager
from sqlite3 import Connection

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import PlainTextResponse

from app.database import get_db, init_db
from app.repository import RunNotFoundError, get_report, get_run, list_runs, save_run
from app.researcher import run_research
from app.schemas import ReportResponse, ResearchRequest, ResearchRun, SourceName, StoredRun
from app.security import require_api_key
from app.sources import SOURCE_REGISTRY


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Radar de tendencias",
    description=(
        "API para investigar temas recientes en fuentes publicas, "
        "puntuar senales y generar reportes Markdown."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["health"])
def root() -> dict[str, str]:
    return {
        "message": "Radar de tendencias funcionando",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/sources", response_model=list[SourceName], tags=["research"])
def available_sources() -> list[str]:
    return list(SOURCE_REGISTRY.keys())


@app.post(
    "/research",
    response_model=ResearchRun,
    status_code=status.HTTP_201_CREATED,
    tags=["research"],
    dependencies=[Depends(require_api_key)],
)
async def create_research(
    request: ResearchRequest,
    db: Connection = Depends(get_db),
) -> ResearchRun:
    run, markdown = await run_research(request)
    save_run(db, run, markdown)
    return run


@app.get(
    "/runs",
    response_model=list[StoredRun],
    tags=["runs"],
    dependencies=[Depends(require_api_key)],
)
def read_runs(db: Connection = Depends(get_db)) -> list[StoredRun]:
    return list_runs(db)


@app.get(
    "/runs/{run_id}",
    response_model=ResearchRun,
    tags=["runs"],
    dependencies=[Depends(require_api_key)],
)
def read_run(run_id: str, db: Connection = Depends(get_db)) -> ResearchRun:
    try:
        return get_run(db, run_id)
    except RunNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigacion no encontrada.",
        ) from error


@app.get(
    "/runs/{run_id}/report",
    response_model=ReportResponse,
    tags=["runs"],
    dependencies=[Depends(require_api_key)],
)
def read_report(run_id: str, db: Connection = Depends(get_db)) -> ReportResponse:
    try:
        markdown = get_report(db, run_id)
    except RunNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigacion no encontrada.",
        ) from error

    return ReportResponse(run_id=run_id, markdown=markdown)


@app.get(
    "/runs/{run_id}/report.md",
    response_class=PlainTextResponse,
    tags=["runs"],
    dependencies=[Depends(require_api_key)],
)
def read_report_markdown(run_id: str, db: Connection = Depends(get_db)) -> str:
    try:
        return get_report(db, run_id)
    except RunNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigacion no encontrada.",
        ) from error
