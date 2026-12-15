from datetime import datetime

from workers.core.db.models.order_book_snapshot import OrderBookSnapshotModel

from app.core.exceptions import InstrumentNotFoundError, SnapshotNotFoundError
from app.repositories.rtds import RTDSRepository


class RTDSService:
    def __init__(self, repository: RTDSRepository) -> None:
        self.repository = repository

    async def _get_instrument_id(
        self,
        identifier: str,
        lookup_by: str,
    ) -> int:
        if lookup_by == "code":
            instrument = await self.repository.get_instrument_by_code(
                identifier,
            )
        elif lookup_by == "symbol":
            instrument = await self.repository.get_instrument_by_symbol(
                identifier,
            )
        else:
            raise ValueError(f"Unsupported lookup type: {lookup_by}")

        if instrument is None:
            raise InstrumentNotFoundError()

        return instrument.id

    async def get_current_snapshot(
        self,
        identifier: str,
        lookup_by: str,
    ) -> OrderBookSnapshotModel:
        instrument_id = await self._get_instrument_id(
            identifier,
            lookup_by,
        )

        snapshot = await self.repository.get_current_snapshot(
            instrument_id,
        )

        if snapshot is None:
            raise SnapshotNotFoundError()

        return snapshot

    async def get_historical_snapshots(
        self,
        identifier: str,
        lookup_by: str,
        limit: int,
        cursor_fetched_at: datetime | None = None,
        cursor_id: int | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> tuple[int, list[OrderBookSnapshotModel], bool]:
        instrument_id = await self._get_instrument_id(
            identifier,
            lookup_by,
        )

        snapshots = await self.repository.get_historical_snapshots(
            instrument_id=instrument_id,
            limit=limit,
            cursor_fetched_at=cursor_fetched_at,
            cursor_id=cursor_id,
            start_date=start_date,
            end_date=end_date,
        )

        has_more = len(snapshots) > limit
        return instrument_id, snapshots[:limit], has_more
