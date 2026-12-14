import json
from redis.asyncio import Redis

from workers.worker_a.schema.order_book import OrderBookSnapshot
from workers.worker_a.schema.events import OrderBookEvent

class RedisPubSubPublisher:
    def __init__(self, redis_client: Redis, channel: str) -> int:
        self._redis = redis_client
        self._channel = channel

    async def publish(self, snapshot: OrderBookSnapshot):
        event = OrderBookEvent(snapshot=snapshot)
        payload = event.model_dump_json()

        subscriber_count = await self._redis.publish(
            self._channel,
            payload
        )

        return subscriber_count