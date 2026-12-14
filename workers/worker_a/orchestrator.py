import asyncio

from collections.abc import Sequence

from workers.worker_a.services.instrument_registry import InstrumentRegistry
from workers.worker_a.services.order_book import OrderBook
from workers.worker_a.ports.event_publisher import OrderBookEventPublisher
from workers.worker_a.schema.instrument import Instrument

class WorkerAOrchestrator:
    def __init__(
        self,
        registry: InstrumentRegistry,
        order_book_service: OrderBook,
        publisher: OrderBookEventPublisher,
        interval_seconds: float = 0.350,
    ) -> None:
        if interval_seconds <= 0:
            raise ValueError("interval_seconds must be greater than zero.")

        self._registry = registry
        self._order_book_service = order_book_service
        self._publisher = publisher
        self._interval = interval_seconds

    async def run(self) -> None:
        await self._registry.initialize()

        instruments = self._registry.get_all()

        if not instruments:
            raise RuntimeError("No instruments registered.")

        loop = asyncio.get_running_loop()
        next_run = loop.time()

        try:
            while True:
                try:
                    await self._run_cycle(instruments)
                except Exception:
                    print("WorkerA cycle failed.")

                cycle_finished = loop.time()

                next_run += self._interval

                if next_run < cycle_finished:
                    next_run = cycle_finished

                wait_time = next_run - loop.time()

                if wait_time > 0:
                    await asyncio.sleep(wait_time)

        finally:
            print("WorkerA stopped.")
    
    async def _run_cycle(self, instruments: Sequence[Instrument]) -> None:
        snapshots = await self._order_book_service.fetch_many(
            instruments
        )

        for snapshot in snapshots:
            await self._publisher.publish(snapshot)
