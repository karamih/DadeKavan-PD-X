from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.mysql import insert as mysql_insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from workers.core.db.models.instrument import InstrumentModel
from workers.core.db.models.order_book_level import OrderBookLevelModel
from workers.core.db.models.order_book_snapshot import OrderBookSnapshotModel
from workers.core.schema.events import OrderBookEvent


class OrderBookRepository:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    @staticmethod
    def _to_mysql_utc(value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Datetime must be timezone-aware.")

        return value.astimezone(timezone.utc).replace(tzinfo=None)

    async def save_snapshot(self, event: OrderBookEvent, received_at: datetime) -> int:
        snapshot_data = event.snapshot
        instrument_data = snapshot_data.instrument

        async with self._session_factory() as session:
            async with session.begin():
                statement = mysql_insert(InstrumentModel).values(
                    instrument_code=instrument_data.instrument_code,
                    symbol=instrument_data.symbol,
                    full_name=instrument_data.full_name,
                    flow=instrument_data.flow,
                    market_segment=instrument_data.market_segment,
                )

                statement = statement.on_duplicate_key_update(
                    symbol=statement.inserted.symbol,
                    full_name=statement.inserted.full_name,
                    flow=statement.inserted.flow,
                    market_segment=statement.inserted.market_segment,
                )

                await session.execute(statement)

                instrument = await session.scalar(
                    select(InstrumentModel).where(
                        InstrumentModel.instrument_code
                        == instrument_data.instrument_code
                    )
                )

                if instrument is None:
                    raise RuntimeError(
                        "Instrument could not be retrieved after upsert."
                    )

                snapshot = OrderBookSnapshotModel(
                    instrument=instrument,
                    fetched_at=self._to_mysql_utc(snapshot_data.fetched_at),
                    received_at=self._to_mysql_utc(received_at),
                    levels=[
                        OrderBookLevelModel(
                            level=level.level,
                            buy_volume=level.buy_volume,
                            buy_orders=level.buy_orders,
                            buy_price=level.buy_price,
                            sell_price=level.sell_price,
                            sell_orders=level.sell_orders,
                            sell_volume=level.sell_volume,
                        )
                        for level in snapshot_data.levels
                    ],
                )

                session.add(snapshot)

                await session.flush()

                return snapshot.id
