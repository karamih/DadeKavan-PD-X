from typing import Protocol

from workers.worker_a.schema.order_book import OrderBookSnapshot


class OrderBookEventPublisher(Protocol):
    async def publish(self, snapshot: OrderBookSnapshot) -> int:
        ...