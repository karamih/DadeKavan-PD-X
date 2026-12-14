import asyncio

import aiohttp
from pretty import pprint

from adapters.aiohttp_client import AioHttpJsonClient
from services.instrument_resolver import InstrumentResolver
from services.instrument_registry import InstrumentRegistry
from constants.endpoints import INSTRUMENT_CODE_URL
from constants.symbols import SYMBOLS


async def main():
    async with aiohttp.ClientSession() as session:
        http_client = AioHttpJsonClient(session=session)

        resolver = InstrumentResolver(http_client=http_client, base_url=INSTRUMENT_CODE_URL)

        registry = InstrumentRegistry(symbols=SYMBOLS, resolver=resolver)
        await registry.initialize()
        for instrument in registry.get_all():   
            pprint(instrument.model_dump())
        


if __name__ == "__main__":
    asyncio.run(main())