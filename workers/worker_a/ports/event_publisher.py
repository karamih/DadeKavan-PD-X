from typing import Protocol

from workers.core.schema.order_book import OrderBookSnapshot


class OrderBookEventPublisher(Protocol):
    async def publish(self, snapshot: OrderBookSnapshot) -> int: ...
