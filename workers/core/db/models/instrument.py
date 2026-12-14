from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from workers.core.db.base import Base


if TYPE_CHECKING:
    from workers.core.db.models.order_book_snapshot import OrderBookSnapshotModel


class InstrumentModel(Base):
    __tablename__ = "instruments"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    instrument_code: Mapped[str] = mapped_column(
        String(32),
        unique=True,
        nullable=False,
    )

    symbol: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    full_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    flow: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    market_segment: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    snapshots: Mapped[list["OrderBookSnapshotModel"]] = relationship(
        back_populates="instrument",
    )
