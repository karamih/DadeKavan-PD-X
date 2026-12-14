from typing import TYPE_CHECKING

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from workers.core.db.base import Base


if TYPE_CHECKING:
    from workers.core.db.models.instrument import InstrumentModel
    from workers.core.db.models.order_book_level import OrderBookLevelModel


class OrderBookSnapshotModel(Base):
    __tablename__ = "order_book_snapshots"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instruments.id", ondelete="RESTRICT"),
        nullable=False,
    )

    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        nullable=False,
    )

    instrument: Mapped["InstrumentModel"] = relationship(
        back_populates="snapshots",
    )

    levels: Mapped[list["OrderBookLevelModel"]] = relationship(
        back_populates="snapshot",
        cascade="all, delete-orphan",
        order_by="OrderBookLevelModel.level",
    )

    __table_args__ = (
        Index("ix_snapshots_instrument_fetched", "instrument_id", "fetched_at"),
    )
