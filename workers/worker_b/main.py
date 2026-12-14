import asyncio

from workers.core.config.settings import settings
from workers.core.redis.client import create_redis_client
from workers.worker_b.adapters.redis_subscriber import RedisPubSubSubscriber
from workers.worker_b.services.event_processor import (
    InvalidOrderBookEventError,
    OrderBookEventProcessor,
)


async def main() -> None:
    redis_client = create_redis_client(
        host=settings.redis_host,
        port=settings.redis_port,
        password=settings.redis_password.get_secret_value(),
        max_connections=settings.redis_max_connections,
    )

    subscriber = RedisPubSubSubscriber(
        redis_client=redis_client,
        channel=settings.redis_channel,
    )

    processor = OrderBookEventProcessor()

    try:
        async for payload in subscriber.subscribe():
            try:
                event = processor.process(payload)

                print(event.model_dump_json(indent=2))

            except InvalidOrderBookEventError:
                print("Failed to process incoming event.")

    finally:
        await redis_client.aclose()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("WorkerB interrupted by user.")
