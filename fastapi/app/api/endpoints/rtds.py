from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, status

from app.api.dependencies import RTDSServiceDependency
from app.core.exceptions import InstrumentNotFoundError, SnapshotNotFoundError
from app.schema.rtds import RTDSHistoricalResponse, RTDSSnapshotResponse


router = APIRouter(prefix="/api/RTDS", tags=["RTDS"])


async def _get_current(
    identifier: str, lookup_by: str, service: RTDSServiceDependency
) -> RTDSSnapshotResponse:
    try:
        snapshot = await service.get_current_snapshot(
            identifier,
            lookup_by,
        )
    except InstrumentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Instrument not found",
        ) from None
    except SnapshotNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No snapshots found for this instrument",
        ) from None

    return RTDSSnapshotResponse.model_validate(snapshot)


async def _get_historical(
    identifier: str,
    lookup_by: str,
    service: RTDSServiceDependency,
    limit: int,
    cursor_fetched_at: datetime | None,
    cursor_id: int | None,
    start_date: datetime | None,
    end_date: datetime | None,
) -> RTDSHistoricalResponse:
    if (cursor_fetched_at is None) != (cursor_id is None):
        raise HTTPException(
            status_code=400,
            detail="Both cursor_fetched_at and cursor_id must be provided together",
        )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="start_date must be earlier than or equal to end_date",
        )

    try:
        instrument_id, snapshots, has_more = await service.get_historical_snapshots(
            identifier=identifier,
            lookup_by=lookup_by,
            limit=limit,
            cursor_fetched_at=cursor_fetched_at,
            cursor_id=cursor_id,
            start_date=start_date,
            end_date=end_date,
        )
    except InstrumentNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Instrument not found",
        ) from None

    last_snapshot = snapshots[-1] if snapshots and has_more else None

    return RTDSHistoricalResponse(
        instrument_id=instrument_id,
        snapshots=[
            RTDSSnapshotResponse.model_validate(snapshot) for snapshot in snapshots
        ],
        next_cursor_fetched_at=(last_snapshot.fetched_at if last_snapshot else None),
        next_cursor_id=last_snapshot.id if last_snapshot else None,
        has_more=has_more,
    )


@router.get("/get/current/{instrument_code}")
async def get_current_by_code(
    instrument_code: str,
    service: RTDSServiceDependency,
) -> RTDSSnapshotResponse:
    return await _get_current(instrument_code, "code", service)


@router.get("/get/historical/{instrument_code}")
async def get_historical_by_code(
    instrument_code: str,
    service: RTDSServiceDependency,
    limit: int = Query(default=100, ge=1, le=500),
    cursor_fetched_at: datetime | None = None,
    cursor_id: int | None = Query(default=None, ge=1),
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> RTDSHistoricalResponse:
    return await _get_historical(
        instrument_code,
        "code",
        service,
        limit,
        cursor_fetched_at,
        cursor_id,
        start_date,
        end_date,
    )


@router.get("/get/current/by-symbol/{symbol}")
async def get_current_by_symbol(
    symbol: str,
    service: RTDSServiceDependency,
) -> RTDSSnapshotResponse:
    return await _get_current(symbol, "symbol", service)


@router.get("/get/historical/by-symbol/{symbol}")
async def get_historical_by_symbol(
    symbol: str,
    service: RTDSServiceDependency,
    limit: int = Query(default=100, ge=1, le=500),
    cursor_fetched_at: datetime | None = None,
    cursor_id: int | None = Query(default=None, ge=1),
    start_date: datetime | None = None,
    end_date: datetime | None = None,
) -> RTDSHistoricalResponse:
    return await _get_historical(
        symbol,
        "symbol",
        service,
        limit,
        cursor_fetched_at,
        cursor_id,
        start_date,
        end_date,
    )
