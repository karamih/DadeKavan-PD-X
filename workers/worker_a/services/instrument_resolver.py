from collections.abc import Sequence

from workers.worker_a.ports.http_client import JsonHttpClient
from workers.worker_a.schema.instrument import Instrument
from workers.worker_a.exceptions.instrument import InstrumentNotFoundError

class InstrumentResolver:
    def __init__(self, http_client: JsonHttpClient, base_url: str) -> None:
        self._http_client = http_client
        self._base_url = base_url

    async def resolve(self, symbol:str) -> Instrument:
        url = f"{self._base_url}{symbol}"

        response = await self._http_client.get_json(url)
        result = response.get("instrumentSearch", [])

        if not result:
                raise InstrumentNotFoundError(f"No instrument found for symbol: {symbol}")
        
        instrument_data = result[0]
        return Instrument(symbol=instrument_data.get("lVal18AFC"),
                              instrument_code=instrument_data.get("insCode"),
                              full_name=instrument_data.get("lVal30"),
                              flow=instrument_data.get("flow"),
                              market_segment=instrument_data.get("flowTitle"))


    async def resolve_many(self, symbols: Sequence[str]) -> list[Instrument]:
        instruments = []
        for symbol in symbols:
            instruments.append(await self.resolve(symbol))
        return instruments