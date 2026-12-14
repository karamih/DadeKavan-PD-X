from typing import Any
from aiohttp import ClientSession


class AioHttpJsonClient:
    def __init__(self, session: ClientSession) -> None:
        self._session = session

    async def get_json(self, url: str) -> Any:
        async with self._session.get(url) as response:
            response.raise_for_status()
            return await response.json()
