from typing import Any
from worker_a.ports.http_client import JsonHttpClient

class OrderBook:
    def __init__(self, http_client:JsonHttpClient, base_url:str) -> None:
        self._http_client = http_client
        self._base_url = base_url
        

    async def get_order_book(self, ins_code:str) -> Any:
        url = f"{self._base_url}{ins_code}"
        return await self._http_client.get_json(url)
        

