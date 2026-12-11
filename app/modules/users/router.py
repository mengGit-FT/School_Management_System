from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.common.dependencies import require_roles
from app.common.enums import Role
from app.db.session import get_db

from . import service
from .models import Users
from .schemas import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["Users CURD Operations"])


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
     return service.create_user(db, data)


@router.get("/", response_model=list[UserRead])
def list_users(
     skip: int = 0,
     limit: int = 50,
     db: Session = Depends(get_db),
     _: Users = Depends(require_roles(Role.ADMIN)),
):
     return service.list_users(db, skip, limit)


@router.get("/{user_id}", response_model=UserRead)
def get_user(
     user_id: int,
     db: Session = Depends(get_db),
     _: Users = Depends(require_roles(Role.ADMIN)),
):
     return service.get_user(db, user_id)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
     user_id: int,
     db: Session = Depends(get_db),
     _: Users = Depends(require_roles(Role.ADMIN)),
):
     service.delete_user(db, user_id)