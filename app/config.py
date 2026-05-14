import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    db_path: Path = Path(os.getenv("RADAR_DB_PATH", "data/radar.db"))
    reports_dir: Path = Path(os.getenv("RADAR_REPORTS_DIR", "reports"))
    github_token: str | None = os.getenv("GITHUB_TOKEN")
    user_agent: str = os.getenv(
        "RADAR_USER_AGENT",
        "radar-tendencias-python/1.0 (+https://github.com/pedromoralesbarra)",
    )
    timeout_seconds: float = float(os.getenv("RADAR_TIMEOUT_SECONDS", "12"))


settings = Settings()
