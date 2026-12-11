from collections.abc import Sequence

from fastapi import APIRouter, Depends, status

from app.common.dependencies import DbSession, get_current_user, require_roles
from app.common.enums import Role
from app.common.pagination import Limit, Skip
from app.common.service import CRUDService


def build_crud_router(
    *,
     prefix: str,
     tag: str,
     service: CRUDService,
     create_schema,
     update_schema,
     read_schema,
     write_roles: Sequence[Role] = (),   # () means admin only
     delete_roles: Sequence[Role] = (),
) -> APIRouter:
     router = APIRouter(prefix=prefix, tags=[tag])
     reader = Depends(get_current_user)               # any logged-in user can read
     writer = Depends(require_roles(*write_roles))
     deleter = Depends(require_roles(*delete_roles))

     @router.get("/", response_model=list[read_schema], dependencies=[reader])
     def list_items(db: DbSession, skip: Skip = 0, limit: Limit = 50):
          return service.list_items(db, skip, limit)

     @router.get("/{item_id}", response_model=read_schema, dependencies=[reader])
     def get_item(db: DbSession, item_id: int):
          return service.get(db, item_id)

     @router.post("/", response_model=read_schema,
               status_code=status.HTTP_201_CREATED, dependencies=[writer])
     def create_item(db: DbSession, data: create_schema):
          return service.create(db, data)

     @router.patch("/{item_id}", response_model=read_schema, dependencies=[writer])
     def update_item(db: DbSession, item_id: int, data: update_schema):
          return service.update(db, item_id, data)

     @router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[deleter])
     def delete_item(db: DbSession, item_id: int):
          service.delete(db, item_id)

     return router