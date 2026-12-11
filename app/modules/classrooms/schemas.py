from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.common.enums import RoomType
from app.common.schemas import ORMModel


def _clean_code(value: str) -> str:
     cleaned = value.strip().upper()
     if not cleaned:
          raise ValueError("Room code cannot be blank")
     return cleaned


def _clean_name(value: str) -> str:
     cleaned = value.strip()
     if not cleaned:
          raise ValueError("Room name cannot be blank")
     return cleaned


def _clean_optional_text(value: str | None) -> str | None:
     if value is None:
          return None
     cleaned = value.strip()
     return cleaned or None


class RoomCreate(BaseModel):
     code: str = Field(min_length=1, max_length=30)
     name: str = Field(min_length=1, max_length=100)
     building: str | None = Field(default=None, max_length=80)
     floor: int | None = Field(default=None, ge=-10, le=200)
     capacity: int = Field(gt=0, le=5000)
     room_type: RoomType = RoomType.LECTURE
     is_active: bool = True

     @field_validator("code")
     @classmethod
     def validate_code(cls, v: str) -> str:
          return _clean_code(v)

     @field_validator("name")
     @classmethod
     def validate_name(cls, v: str) -> str:
          return _clean_name(v)

     @field_validator("building")
     @classmethod
     def validate_building(cls, v: str | None) -> str | None:
          return _clean_optional_text(v)


class RoomUpdate(BaseModel):
     code: str | None = Field(default=None, min_length=1, max_length=30)
     name: str | None = Field(default=None, min_length=1, max_length=100)
     building: str | None = Field(default=None, max_length=80)
     floor: int | None = Field(default=None, ge=-10, le=200)
     capacity: int | None = Field(default=None, gt=0, le=5000)
     room_type: RoomType | None = None
     is_active: bool | None = None

     @field_validator("code")
     @classmethod
     def validate_code(cls, v: str | None) -> str | None:
          return _clean_code(v) if v is not None else None

     @field_validator("name")
     @classmethod
     def validate_name(cls, v: str | None) -> str | None:
          return _clean_name(v) if v is not None else None

     @field_validator("building")
     @classmethod
     def validate_building(cls, v: str | None) -> str | None:
          return _clean_optional_text(v)


class RoomRead(ORMModel):
     id: int
     code: str
     name: str
     building: str | None
     floor: int | None
     capacity: int
     room_type: RoomType
     is_active: bool
     create_at: datetime
     update_at: datetime
