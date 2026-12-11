from sqlalchemy import CheckConstraint, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.common.enums import RoomType
from app.db.mixins import TimestampMixin
from app.db.session import Base
from app.db.types import enum_col


class Room(TimestampMixin, Base):
     __tablename__ = "rooms"
     __table_args__ = (
          CheckConstraint("capacity > 0", name="ck_rooms_capacity_positive"),
     )

     id: Mapped[int] = mapped_column(primary_key=True)
     code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
     name: Mapped[str] = mapped_column(String(100))
     building: Mapped[str | None] = mapped_column(String(80), nullable=True)
     floor: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
     capacity: Mapped[int] = mapped_column(SmallInteger)
     room_type: Mapped[RoomType] = mapped_column(
          enum_col(RoomType, length=20), default=RoomType.LECTURE
     )
     is_active: Mapped[bool] = mapped_column(default=True)
