import asyncio

import aiohttp

from worker_a.adapters.aiohttp_client import AioHttpJsonClient
from worker_a.order_book import OrderBook

BASE_URL = "https://cdn.tsetmc.com/api/BestLimits/"
INS_CODE = "2400322364771558"

async def main():
    async with aiohttp.ClientSession() as session:
        http_client = AioHttpJsonClient(session=session)
        order_book = OrderBook(
            http_client=http_client,
            base_url=BASE_URL
        )

        data = await order_book.get_order_book(ins_code=INS_CODE)
        print(data)


if __name__ == "__main__":
    asyncio.run(main())