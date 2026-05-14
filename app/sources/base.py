from abc import ABC, abstractmethod

import httpx

from app.config import settings
from app.schemas import Signal, SourceName


class SourceError(Exception):
    pass


class BaseSource(ABC):
    name: SourceName

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self.client = client

    def headers(self) -> dict[str, str]:
        return {"User-Agent": settings.user_agent}

    @abstractmethod
    async def search(self, topic: str, days: int, limit: int) -> list[Signal]:
        raise NotImplementedError

    async def get(self, url: str, **kwargs) -> httpx.Response:
        if self.client is not None:
            response = await self.client.get(
                url,
                headers=self.headers(),
                timeout=settings.timeout_seconds,
                **kwargs,
            )
        else:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    headers=self.headers(),
                    timeout=settings.timeout_seconds,
                    **kwargs,
                )

        response.raise_for_status()
        return response
