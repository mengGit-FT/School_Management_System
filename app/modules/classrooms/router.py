from fastapi import APIRouter, Depends, Query

from app.common.dependencies import DbSession, get_current_user
from app.common.enums import Role, RoomType
from app.common.pagination import Limit, Skip
from app.common.router import build_crud_router

from . import service
from .schemas import RoomCreate, RoomRead, RoomUpdate

router = APIRouter(prefix="/classrooms", tags=["Classrooms"])


@router.get(
     "/search",
     response_model=list[RoomRead],
     dependencies=[Depends(get_current_user)],
)
def search_classrooms(
     db: DbSession,
     room_type: RoomType | None = None,
     building: str | None = None,
     min_capacity: int | None = Query(default=None, ge=1),
     is_active: bool | None = None,
     q: str | None = None,
     skip: Skip = 0,
     limit: Limit = 50,
):
     return service.search_rooms(
          db,
          room_type=room_type,
          building=building,
          min_capacity=min_capacity,
          is_active=is_active,
          q=q,
          skip=skip,
          limit=limit,
     )


router.include_router(
     build_crud_router(
          prefix="",
          tag="Classrooms",
          service=service.crud,
          create_schema=RoomCreate,
          update_schema=RoomUpdate,
          read_schema=RoomRead,
          write_roles=(Role.REGISTRAR,),
          delete_roles=(),
     )
)
