from typing import Any, Protocol


class JsonHttpClient(Protocol):
    async def get_json(self, url:str) -> Any:
        ...