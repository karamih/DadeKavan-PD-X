from typing import TYPE_CHECKING

from decimal import Decimal

from sqlalchemy import BigInteger, ForeignKey, Integer, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from workers.core.db.base import Base


if TYPE_CHECKING:
    from workers.core.db.models.order_book_snapshot import OrderBookSnapshotModel


class OrderBookLevelModel(Base):
    __tablename__ = "order_book_levels"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    snapshot_id: Mapped[int] = mapped_column(
        ForeignKey("order_book_snapshots.id", ondelete="CASCADE"),
        nullable=False,
    )

    level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    buy_volume: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    buy_orders: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    buy_price: Mapped[Decimal] = mapped_column(
        Numeric(20, 4),
        nullable=False,
    )

    sell_price: Mapped[Decimal] = mapped_column(
        Numeric(20, 4),
        nullable=False,
    )

    sell_orders: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    sell_volume: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    snapshot: Mapped["OrderBookSnapshotModel"] = relationship(
        back_populates="levels",
    )

    __table_args__ = (
        UniqueConstraint(
            "snapshot_id",
            "level",
            name="uq_snapshot_level",
        ),
    )
