import asyncio
from datetime import datetime, timezone
from collections.abc import Sequence

from workers.worker_a.ports.http_client import JsonHttpClient
from workers.worker_a.schema.instrument import Instrument
from workers.worker_a.schema.order_book import OrderBookLevel, OrderBookSnapshot
from workers.worker_a.exceptions.order_book import OrderBookDataError


class OrderBook:
    def __init__(
        self, http_client: JsonHttpClient, base_url: str, max_concurrency: int = 5
    ) -> None:
        if max_concurrency < 1:
            raise ValueError("max_concurrency must be greater than zero.")
        self._http_client = http_client
        self._base_url = base_url
        self._semaphor = asyncio.Semaphore(max_concurrency)

    async def fetch(self, instrument: Instrument) -> OrderBookLevel:
        url = f"{self._base_url}{instrument.instrument_code}"

        response = await self._http_client.get_json(url)
        raw_levels = response.get("bestLimits")

        if not isinstance(raw_levels, list) or not raw_levels:
            raise OrderBookDataError(
                f"No order book data returned for {instrument.symbol}"
            )

        levels = [
            OrderBookLevel(
                level=level["number"],
                buy_volume=level["qTitMeDem"],
                buy_orders=level["zOrdMeDem"],
                buy_price=level["pMeDem"],
                sell_price=level["pMeOf"],
                sell_orders=level["zOrdMeOf"],
                sell_volume=level["qTitMeOf"],
            )
            for level in raw_levels
        ]

        return OrderBookSnapshot(
            fetched_at=datetime.now(timezone.utc), instrument=instrument, levels=levels
        )

    async def fetch_many(
        self, instruments: Sequence[Instrument]
    ) -> list[OrderBookSnapshot]:
        async def fetch_with_limit(instrument: Instrument) -> OrderBookSnapshot:
            async with self._semaphor:
                return await self.fetch(instrument)

        return await asyncio.gather(
            *(fetch_with_limit(instrument) for instrument in instruments)
        )
