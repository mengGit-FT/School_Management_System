from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
import jwt
from sqlalchemy.orm import Session

from app.common.enums import Role
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.modules.users.models import Users

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
     db: DbSession, token: Annotated[str, Depends(oauth2_scheme)]
) -> Users:
     try:
          payload = decode_access_token(token)
     except jwt.InvalidTokenError:
          raise UnauthorizedError("Invalid or expired token")

     if not payload or payload.get("type") != "access" or "sub" not in payload:
          raise UnauthorizedError("Invalid or expired token")
     try:
          user_id = int(payload["sub"])
     except (TypeError, ValueError):
          raise UnauthorizedError("Invalid or expired token")
     user = db.get(Users, user_id)  # role always comes from the DB, never from the token
     if user is None or not user.is_active:
          raise UnauthorizedError("Invalid or expired token")
     return user


get_current_active_user = get_current_user


def require_roles(*roles: Role):
     """Admin is always allowed. require_roles() means admin only."""
     allowed = set(roles) | {Role.ADMIN}

     def checker(user: Annotated[Users, Depends(get_current_user)]) -> Users:
          if user.role not in allowed:
               raise ForbiddenError("You do not have permission for this action")
          return user

     return checker


CurrentUser = Annotated[Users, Depends(get_current_user)]