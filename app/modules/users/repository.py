from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.enums import Role

from .models import Users


def get_all_users(db: Session, skip: int = 0, limit: int = 50):
     limit = min(limit, 100)  # cap page size
     return list(db.scalars(select(Users).offset(skip).limit(limit)).all())


def get_user_by_id(db: Session, user_id: int):
     return db.get(Users, user_id)


def get_user_by_email(db: Session, email: str):
     return db.scalar(select(Users).where(Users.email == email))


def get_user_by_username(db: Session, username: str):
     return db.scalar(select(Users).where(Users.username == username))


def create_user(
     db: Session,
     username: str,
     email: str,
     password_hash: str,
     role: Role = Role.STUDENT,
):
     user = Users(
          username=username,
          email=email,
          password_hash=password_hash,
          role=role,
     )
     db.add(user)
     db.commit()
     db.refresh(user)
     return user


def update_password(db: Session, user: Users, password_hash: str):
     user.password_hash = password_hash
     db.commit()
     db.refresh(user)
     return user


def delete_user(db: Session, user: Users):
     db.delete(user)
     db.commit()