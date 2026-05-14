from datetime import UTC, datetime

from app.schemas import Signal
from app.sources.base import BaseSource


class RedditSource(BaseSource):
    name = "reddit"
    api_url = "https://www.reddit.com/search.json"

    async def search(self, topic: str, days: int, limit: int) -> list[Signal]:
        response = await self.get(
            self.api_url,
            params={
                "q": topic,
                "sort": "new",
                "t": "month" if days <= 31 else "year",
                "limit": limit,
            },
        )
        data = response.json()
        signals: list[Signal] = []

        for child in data.get("data", {}).get("children", []):
            item = child.get("data", {})
            ups = int(item.get("ups") or 0)
            comments = int(item.get("num_comments") or 0)

            signals.append(
                Signal(
                    source=self.name,
                    title=item.get("title") or "Reddit post",
                    url=f"https://www.reddit.com{item.get('permalink', '')}",
                    summary=item.get("selftext") or "",
                    author=item.get("author") or "",
                    published_at=_parse_epoch(item.get("created_utc")),
                    engagement=ups + comments,
                    metadata={
                        "subreddit": item.get("subreddit"),
                        "ups": ups,
                        "comments": comments,
                    },
                )
            )

        return signals


def _parse_epoch(value: float | int | None) -> datetime | None:
    if value is None:
        return None

    return datetime.fromtimestamp(float(value), tz=UTC)
