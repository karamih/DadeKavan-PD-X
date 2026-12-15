from datetime import datetime

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from workers.core.db.models.instrument import InstrumentModel
from workers.core.db.models.order_book_snapshot import OrderBookSnapshotModel


class RTDSRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_instrument_by_code(
        self,
        instrument_code: str,
    ) -> InstrumentModel | None:
        statement = select(InstrumentModel).where(
            InstrumentModel.instrument_code == instrument_code,
        )

        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_instrument_by_symbol(
        self,
        symbol: str,
    ) -> InstrumentModel | None:
        statement = select(InstrumentModel).where(
            InstrumentModel.symbol == symbol,
        )

        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_current_snapshot(
        self,
        instrument_id: int,
    ) -> OrderBookSnapshotModel | None:
        statement = (
            select(OrderBookSnapshotModel)
            .where(
                OrderBookSnapshotModel.instrument_id == instrument_id,
            )
            .options(selectinload(OrderBookSnapshotModel.levels))
            .order_by(
                OrderBookSnapshotModel.fetched_at.desc(),
                OrderBookSnapshotModel.id.desc(),
            )
            .limit(1)
        )

        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_historical_snapshots(
        self,
        instrument_id: int,
        limit: int,
        cursor_fetched_at: datetime | None = None,
        cursor_id: int | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[OrderBookSnapshotModel]:
        conditions = [
            OrderBookSnapshotModel.instrument_id == instrument_id,
        ]

        if cursor_fetched_at is not None and cursor_id is not None:
            conditions.append(
                or_(
                    OrderBookSnapshotModel.fetched_at < cursor_fetched_at,
                    and_(
                        OrderBookSnapshotModel.fetched_at == cursor_fetched_at,
                        OrderBookSnapshotModel.id < cursor_id,
                    ),
                )
            )

        if start_date is not None:
            conditions.append(
                OrderBookSnapshotModel.fetched_at >= start_date,
            )

        if end_date is not None:
            conditions.append(
                OrderBookSnapshotModel.fetched_at <= end_date,
            )

        statement = (
            select(OrderBookSnapshotModel)
            .where(*conditions)
            .options(selectinload(OrderBookSnapshotModel.levels))
            .order_by(
                OrderBookSnapshotModel.fetched_at.desc(),
                OrderBookSnapshotModel.id.desc(),
            )
            .limit(limit + 1)
        )

        result = await self.session.execute(statement)
        return list(result.scalars().all())
