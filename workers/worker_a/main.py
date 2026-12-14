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
from workers.worker_a.orchestrator import WorkerAOrchestrator
from workers.core.config.redis import redis_settings
from workers.core.config.worker_a import worker_a_settings


async def main() -> None:
    redis_client = create_redis_client(
        host=redis_settings.redis_host,
        password=redis_settings.redis_password.get_secret_value(),
        port=redis_settings.redis_port,
    )

    try:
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

            order_book_service = OrderBook(
                http_client=http_client,
                base_url=ORDER_BOOK_URL,
                max_concurrency=worker_a_settings.worker_a_max_concurrency,
            )

            publisher = RedisPubSubPublisher(
                redis_client=redis_client,
                channel=redis_settings.redis_channel,
            )

            orchestrator = WorkerAOrchestrator(
                registry=registry,
                order_book_service=order_book_service,
                publisher=publisher,
                interval_seconds=worker_a_settings.worker_a_polling_interval,
            )

            await orchestrator.run()

    finally:
        await redis_client.aclose()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nWorkerA interrupted by user.")
