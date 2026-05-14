from datetime import UTC, datetime, timedelta

from app.config import settings
from app.schemas import Signal
from app.sources.base import BaseSource


class GitHubSource(BaseSource):
    name = "github"
    api_url = "https://api.github.com/search/repositories"

    def headers(self) -> dict[str, str]:
        headers = super().headers()
        headers["Accept"] = "application/vnd.github+json"

        if settings.github_token:
            headers["Authorization"] = f"Bearer {settings.github_token}"

        return headers

    async def search(self, topic: str, days: int, limit: int) -> list[Signal]:
        since = (datetime.now(UTC) - timedelta(days=days)).date().isoformat()
        query = f"{topic} pushed:>{since}"
        response = await self.get(
            self.api_url,
            params={
                "q": query,
                "sort": "stars",
                "order": "desc",
                "per_page": limit,
            },
        )
        data = response.json()
        signals: list[Signal] = []

        for item in data.get("items", []):
            stars = int(item.get("stargazers_count") or 0)
            forks = int(item.get("forks_count") or 0)
            watchers = int(item.get("watchers_count") or 0)

            signals.append(
                Signal(
                    source=self.name,
                    title=item.get("full_name") or item.get("name") or "GitHub repository",
                    url=item.get("html_url") or "",
                    summary=item.get("description") or "",
                    author=item.get("owner", {}).get("login") or "",
                    published_at=_parse_datetime(item.get("pushed_at")),
                    engagement=stars + forks + watchers,
                    metadata={
                        "stars": stars,
                        "forks": forks,
                        "watchers": watchers,
                        "language": item.get("language"),
                    },
                )
            )

        return signals


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None

    return datetime.fromisoformat(value.replace("Z", "+00:00"))
