import asyncio

import aiohttp

from workers.core.redis.client import create_redis_client
from workers.worker_a.adapters.aiohttp_client import AioHttpJsonClient
from workers.worker_a.adapters.redis_publisher import RedisPubSubPublisher

from workers.worker_a.constants.endpoints import INSTRUMENT_CODE_URL, ORDER_BOOK_URL
from workers.worker_a.constants.symbols import SYMBOLS

from workers.worker_a.services.instrument_resolver import InstrumentResolver
from workers.worker_a.services.instrument_registry import InstrumentRegistry
from workers.worker_a.services.order_book import OrderBook


async def main() -> None:
    redis_client = create_redis_client(host="127.0.0.1",port=6204)

    try:
        await redis_client.ping()
        print("Redis connection successful.")

        publisher = RedisPubSubPublisher(
            redis_client=redis_client,
            channel="Dade",
        )

        async with aiohttp.ClientSession() as session:
            http_client = AioHttpJsonClient(session=session)

            resolver = InstrumentResolver(
                http_client=http_client,
                base_url=INSTRUMENT_CODE_URL,
            )

            registry = InstrumentRegistry(
                symbols=SYMBOLS,
                resolver=resolver,
            )

            await registry.initialize()

            order_book_service = OrderBook(
                http_client=http_client,
                base_url=ORDER_BOOK_URL,
                max_concurrency=5,
            )

            instruments = registry.get_all()

            snapshots = await order_book_service.fetch_many(instruments)

            for snapshot in snapshots:
                subscriber_count = await publisher.publish(snapshot)

                print(
                    f"Published: {snapshot.instrument.symbol} | "
                    f"Subscribers: {subscriber_count}"
                )

    finally:
        await redis_client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
