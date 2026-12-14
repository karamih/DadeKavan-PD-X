from collections.abc import Sequence

from workers.worker_a.services.instrument_resolver import InstrumentResolver
from workers.worker_a.schema.instrument import Instrument


class InstrumentRegistry:
    def __init__(self, symbols: Sequence[str], resolver: InstrumentResolver) -> None:
        self._symbols = tuple(symbols)
        self._resolver = resolver
        self._registry: dict[str, Instrument] = {}

    @property
    def is_initialized(self) -> bool:
        return bool(
            self._symbols and all(symbol in self._registry for symbol in self._symbols)
        )

    async def initialize(self) -> None:
        if self.is_initialized:
            return

        instruments = await self._resolver.resolve_many(self._symbols)

        self._registry = {
            symbol: instrument
            for symbol, instrument in zip(self._symbols, instruments, strict=True)
        }

    def get_by_symbol(self, symbol: str) -> Instrument | None:
        return self._registry.get(symbol)

    def get_by_code(self, instrument_code: str) -> Instrument | None:
        return next(
            (
                instrument
                for instrument in self._registry.values()
                if instrument.instrument_code == instrument_code
            ),
            None,
        )

    def get_all(self) -> list[Instrument]:
        return list(self._registry.values())
