from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

_hasher = PasswordHash.recommended()  # Argon2


def hash_password(password: str) -> str:
     return _hasher.hash(password)


def verify_password(password: str, hashed: str) -> bool:
     return _hasher.verify(password, hashed)


def create_access_token(
     subject: str | int,
     extra_claims: dict[str, Any] | None = None,
     expires_minutes: int | None = None,
) -> str:
     now = datetime.now(timezone.utc)
     expire = now + timedelta(
          minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
     )
     payload: dict[str, Any] = {
          "sub": str(subject),
          "iat": now,
          "exp": expire,
          "type": "access",
     }
     if extra_claims:
          payload.update(extra_claims)
     return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
     return jwt.decode(
          token,
          settings.SECRET_KEY,
          algorithms=[settings.JWT_ALGORITHM],
     )


def generate_otp(length: int = 6) -> str:
     upper = 10**length
     return f"{secrets.randbelow(upper):0{length}d}"


def hash_otp(otp: str) -> str:
     return hmac.new(
          settings.SECRET_KEY.encode("utf-8"),
          otp.encode("utf-8"),
          hashlib.sha256,
     ).hexdigest()


def verify_otp(otp: str, otp_hash: str) -> bool:
     expected = hash_otp(otp)
     return hmac.compare_digest(expected, otp_hash)