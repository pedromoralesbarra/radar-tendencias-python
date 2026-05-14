from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


SourceName = Literal["hackernews", "github", "reddit"]


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=120, examples=["fastapi jobs"])
    days: int = Field(default=30, ge=1, le=90)
    limit_per_source: int = Field(default=8, ge=1, le=25)
    sources: list[SourceName] | None = None


class Signal(BaseModel):
    source: SourceName
    title: str
    url: HttpUrl | str
    summary: str = ""
    author: str = ""
    published_at: datetime | None = None
    engagement: int = 0
    score: float = 0
    metadata: dict[str, object] = Field(default_factory=dict)


class SourceStatus(BaseModel):
    source: SourceName
    ok: bool
    items: int
    error: str | None = None


class ResearchRun(BaseModel):
    id: str
    topic: str
    days: int
    created_at: datetime
    total_signals: int
    sources: list[SourceStatus]
    top_signals: list[Signal]
    report_path: str | None = None


class StoredRun(BaseModel):
    id: str
    topic: str
    days: int
    created_at: datetime
    total_signals: int


class ReportResponse(BaseModel):
    run_id: str
    markdown: str
