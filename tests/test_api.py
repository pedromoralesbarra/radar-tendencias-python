from collections.abc import Generator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.database import get_connection, get_db, init_db
from app.main import app
from app.schemas import ResearchRequest, ResearchRun, Signal, SourceStatus


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient]:
    db_path = tmp_path / "radar.db"
    init_db(db_path)

    def override_get_db() -> Generator:
        connection = get_connection(db_path)
        try:
            yield connection
        finally:
            connection.close()

    async def fake_run_research(request: ResearchRequest):
        run = ResearchRun(
            id="fake123",
            topic=request.topic,
            days=request.days,
            created_at=datetime.now(UTC),
            total_signals=1,
            sources=[SourceStatus(source="github", ok=True, items=1)],
            top_signals=[
                Signal(
                    source="github",
                    title="example/repo",
                    url="https://github.com/example/repo",
                    summary="Example signal",
                    engagement=42,
                    score=90,
                )
            ],
            report_path="reports/fake.md",
        )
        return run, "# Fake report"

    app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setattr("app.main.run_research", fake_run_research)

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_health(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_research_and_get_report(client: TestClient) -> None:
    response = client.post("/research", json={"topic": "fastapi jobs"})

    assert response.status_code == 201
    run_id = response.json()["id"]

    report_response = client.get(f"/runs/{run_id}/report.md")

    assert report_response.status_code == 200
    assert "# Fake report" in report_response.text


def test_api_key_protects_private_endpoints(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("RADAR_API_KEY", "test-secret")

    response = client.get("/runs")
    assert response.status_code == 401

    authorized_response = client.get(
        "/runs",
        headers={"X-API-Key": "test-secret"},
    )
    assert authorized_response.status_code == 200

    health_response = client.get("/health")
    assert health_response.status_code == 200
