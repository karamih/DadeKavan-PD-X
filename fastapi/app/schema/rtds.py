from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class OrderBookLevelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    level: int
    buy_volume: int
    buy_orders: int
    buy_price: Decimal
    sell_price: Decimal
    sell_orders: int
    sell_volume: int


class RTDSSnapshotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    instrument_id: int
    fetched_at: datetime
    received_at: datetime
    levels: list[OrderBookLevelResponse]


class RTDSHistoricalResponse(BaseModel):
    instrument_id: int
    snapshots: list[RTDSSnapshotResponse]
    next_cursor_fetched_at: datetime | None
    next_cursor_id: int | None
    has_more: bool
