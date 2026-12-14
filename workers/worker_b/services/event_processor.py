from pydantic import ValidationError

from workers.core.schema.events import OrderBookEvent
from workers.worker_b.exceptions.order_book import InvalidOrderBookEventError


class OrderBookEventProcessor:
    def process(self, payload: str) -> OrderBookEvent:
        try:
            return OrderBookEvent.model_validate_json(payload)

        except ValidationError as exc:
            raise InvalidOrderBookEventError(
                "Received an invalid order book event."
            ) from exc
