from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.common.crud import CRUDBase
from app.common.enums import RoomType

from .models import Room


class RoomRepository(CRUDBase[Room]):
     def search(
          self,
          db: Session,
          *,
          room_type: RoomType | None = None,
          building: str | None = None,
          min_capacity: int | None = None,
          is_active: bool | None = None,
          q: str | None = None,
          skip: int = 0,
          limit: int = 50,
     ) -> list[Room]:
          stmt = select(Room)
          if room_type is not None:
               stmt = stmt.where(Room.room_type == room_type)
          if building is not None and building.strip():
               stmt = stmt.where(Room.building.ilike(f"%{building.strip()}%"))
          if min_capacity is not None:
               stmt = stmt.where(Room.capacity >= min_capacity)
          if is_active is not None:
               stmt = stmt.where(Room.is_active.is_(is_active))
          if q is not None and q.strip():
               pattern = f"%{q.strip()}%"
               stmt = stmt.where(
                    or_(Room.code.ilike(pattern), Room.name.ilike(pattern))
               )

          stmt = stmt.order_by(Room.id).offset(skip).limit(min(limit, 100))
          return list(db.scalars(stmt).all())


room_repo = RoomRepository(Room)
