from datetime import UTC, datetime, timedelta

from app.schemas import Signal
from app.sources.base import BaseSource


class HackerNewsSource(BaseSource):
    name = "hackernews"
    api_url = "https://hn.algolia.com/api/v1/search_by_date"

    async def search(self, topic: str, days: int, limit: int) -> list[Signal]:
        since = int((datetime.now(UTC) - timedelta(days=days)).timestamp())
        response = await self.get(
            self.api_url,
            params={
                "query": topic,
                "tags": "story",
                "numericFilters": f"created_at_i>{since}",
                "hitsPerPage": limit,
            },
        )
        data = response.json()
        signals: list[Signal] = []

        for hit in data.get("hits", []):
            title = hit.get("title") or hit.get("story_title") or "Untitled HN item"
            url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
            points = int(hit.get("points") or 0)
            comments = int(hit.get("num_comments") or 0)

            signals.append(
                Signal(
                    source=self.name,
                    title=title,
                    url=url,
                    summary=hit.get("story_text") or "",
                    author=hit.get("author") or "",
                    published_at=_parse_datetime(hit.get("created_at")),
                    engagement=points + comments,
                    metadata={
                        "points": points,
                        "comments": comments,
                        "hn_id": hit.get("objectID"),
                    },
                )
            )

        return signals


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None

    return datetime.fromisoformat(value.replace("Z", "+00:00"))
