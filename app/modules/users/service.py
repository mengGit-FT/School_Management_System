from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.common.enums import Role
from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password

from . import repository as repo
from .schemas import UserCreate


def create_user(db: Session, data: UserCreate):
     if repo.get_user_by_username(db, data.username):
          raise ConflictError("Username already taken")
     if repo.get_user_by_email(db, data.email):
          raise ConflictError("Email already registered")
     try:
          # Public signup is always a student. Privileged roles are created
          # only by the admin seeder or by an admin endpoint.
          return repo.create_user(
               db,
               username=data.username,
               email=data.email,
               password_hash=hash_password(data.password),
               role=Role.STUDENT,
          )
     except IntegrityError:  # two requests racing with the same username/email
          db.rollback()
          raise ConflictError("Username or email already registered")

def list_users(db: Session, skip: int = 0, limit: int = 50):
     return repo.get_all_users(db, skip, limit)


def get_user(db: Session, user_id: int):
     user = repo.get_user_by_id(db, user_id)
     if not user:
          raise NotFoundError("User")
     return user


def delete_user(db: Session, user_id: int):
     user = get_user(db, user_id)
     repo.delete_user(db, user)