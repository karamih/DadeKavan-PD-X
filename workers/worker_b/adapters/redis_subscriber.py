from collections.abc import AsyncIterator

from redis.asyncio import Redis


class RedisPubSubSubscriber:
    def __init__(self, redis_client: Redis, channel: str) -> None:
        self._redis = redis_client
        self._channel = channel

    async def subscribe(self) -> AsyncIterator[str]:
        pubsub = self._redis.pubsub()
        try:
            await pubsub.subscribe(self._channel)
            async for message in pubsub.listen():
                if message["type"] != "message":
                    continue
                yield message["data"]
        finally:
            await pubsub.aclose()
