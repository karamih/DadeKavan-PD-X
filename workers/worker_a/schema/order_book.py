from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel
from workers.worker_a.schema.instrument import Instrument


class OrderBookLevel(BaseModel):
    level: int
    buy_volume: int
    buy_orders: int
    buy_price: Decimal
    sell_price: Decimal
    sell_orders: int
    sell_volume: int


class OrderBookSnapshot(BaseModel):
    fetched_at: datetime
    instrument: Instrument
    levels: list[OrderBookLevel]
