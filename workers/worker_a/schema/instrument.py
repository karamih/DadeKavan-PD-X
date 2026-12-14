from pydantic import BaseModel


class Instrument(BaseModel):
    symbol: str
    instrument_code: str
    full_name: str
    flow: int
    market_segment: str
