from typing import Literal

from pydantic import BaseModel

from workers.worker_a.schema.order_book import OrderBookSnapshot


class OrderBookEvent(BaseModel):
    event_type: Literal["order_book_snapshot"] = "order_book_snapshot"
    schema_version: int = 1
    snapshot: OrderBookSnapshot
