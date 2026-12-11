from pydantic import ValidationError

import app.db.base  # noqa: F401  (registers all models)
from app.common.enums import Role
from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.modules.users import repository as repo
from app.modules.users.schemas import UserCreate


def seed_admin() -> None:
     if not settings.ADMIN_EMAIL or not settings.ADMIN_PASSWORD:
          print("ADMIN_EMAIL and ADMIN_PASSWORD must be set in .env")
          return

     try:
          data = UserCreate(
               username=settings.ADMIN_USERNAME,
               email=settings.ADMIN_EMAIL,
               password=settings.ADMIN_PASSWORD,
          )
     except ValidationError as e:
          print("Invalid admin credentials in .env:")
          for err in e.errors():
               print(f"  - {err['loc'][-1]}: {err['msg']}")
          return

     db = SessionLocal()
     try:
          existing = repo.get_user_by_email(db, data.email)
          if existing:
               changed = False
               if existing.role != Role.ADMIN:
                    existing.role = Role.ADMIN
                    changed = True
               if not existing.is_active:
                    existing.is_active = True
                    changed = True
               if existing.username != data.username:
                    conflict = repo.get_user_by_username(db, data.username)
                    if conflict and conflict.id != existing.id:
                         print(
                              f"Warning: cannot update admin username to '{data.username}'; already taken by {conflict.email}."
                         )
                    else:
                         existing.username = data.username
                         changed = True
               if changed:
                    db.commit()
                    db.refresh(existing)
                    print(
                         f"Admin updated: {existing.username} <{existing.email}> (id={existing.id})"
                    )
               else:
                    print(
                         f"Admin already exists: {existing.username} <{existing.email}>. Nothing changed."
                    )
               return

          existing_by_username = repo.get_user_by_username(db, data.username)
          if existing_by_username:
               print(
                    f"Cannot seed admin: username '{data.username}' is already used by {existing_by_username.email}."
               )
               return

          user = repo.create_user(
               db,
               username=data.username,
               email=data.email,
               password_hash=hash_password(data.password),
               role=Role.ADMIN,
          )
          print(f"Admin created: {user.username} <{user.email}> (id={user.id})")
     finally:
          db.close()


if __name__ == "__main__":
     seed_admin()