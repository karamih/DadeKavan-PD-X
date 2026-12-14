import asyncio
from datetime import datetime, timezone

from workers.core.config.redis import redis_settings
from workers.core.redis.client import create_redis_client
from workers.worker_b.adapters.redis_subscriber import RedisPubSubSubscriber
from workers.worker_b.services.event_processor import (
    InvalidOrderBookEventError,
    OrderBookEventProcessor,
)
from workers.core.db.dependencies import database

from workers.worker_b.repositories.order_book_repository import (
    OrderBookRepository,
)


async def main() -> None:
    redis_client = None
    try:
        await database.ping()
        print("MySQL connection established.")
        repository = OrderBookRepository(session_factory=database.session_factory)

        redis_client = create_redis_client(
            host=redis_settings.redis_host,
            port=redis_settings.redis_port,
            password=redis_settings.redis_password.get_secret_value(),
            max_connections=redis_settings.redis_max_connections,
        )

        subscriber = RedisPubSubSubscriber(
            redis_client=redis_client,
            channel=redis_settings.redis_channel,
        )

        processor = OrderBookEventProcessor()

        async for payload in subscriber.subscribe():
            received_at = datetime.now(timezone.utc)

            try:
                event = processor.process(payload)

                await repository.save_snapshot(event=event, received_at=received_at)

            except InvalidOrderBookEventError:
                print("Failed to process incoming event.")

    finally:
        if redis_client is not None:
            await redis_client.aclose()
        await database.close()
        print("WorkerB stopped.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("WorkerB interrupted by user.")
