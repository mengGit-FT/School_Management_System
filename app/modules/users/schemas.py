from datetime import datetime
import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from app.common.enums import Role

USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_.-]+$")


def validate_strong_password(v: str) -> str:
     if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v):
          raise ValueError("Password must contain at least one letter and one digit")
     return v


def normalize_and_validate_username(v: str) -> str:
     cleaned = v.strip().lower()
     if len(cleaned) < 3 or len(cleaned) > 50:
          raise ValueError("Username must be between 3 and 50 characters")
     if not USERNAME_PATTERN.match(cleaned):
          raise ValueError(
               "Username may only contain letters, numbers, underscores, dots, and hyphens"
          )
     return cleaned


class UserCreate(BaseModel):
     username: str = Field(min_length=3, max_length=50)
     email: EmailStr
     password: str = Field(min_length=8, max_length=128)

     @field_validator("username")
     @classmethod
     def validate_username(cls, v: str) -> str:
          return normalize_and_validate_username(v)

     @field_validator("email")
     @classmethod
     def normalize_email(cls, v: str) -> str:
          return v.strip().lower()

     @field_validator("password")
     @classmethod
     def strong_password(cls, v: str) -> str:
          return validate_strong_password(v)


class UserRead(BaseModel):
     model_config = ConfigDict(from_attributes=True)

     id: int
     username: str
     email: EmailStr
     role: Role
     is_active: bool
     created_at: datetime
     updated_at: datetime