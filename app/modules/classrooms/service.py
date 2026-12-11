from sqlalchemy.orm import Session

from app.common.enums import RoomType
from app.common.service import CRUDService

from .models import Room
from .repository import room_repo

crud = CRUDService[Room](
     repo=room_repo,
     label="Room",
     unique_fields=("code",),
)


def search_rooms(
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
     return room_repo.search(
          db,
          room_type=room_type,
          building=building,
          min_capacity=min_capacity,
          is_active=is_active,
          q=q,
          skip=skip,
          limit=limit,
     )
