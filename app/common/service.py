from collections.abc import Iterable
from contextlib import contextmanager
from typing import Any, Generic
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.common.crud import CRUDBase, ModelT
from app.core.exceptions import (
     AppException, ConflictError,
     NotFoundError, ValidationFailedError
)

def translate_integrity_error(exc: IntegrityError) -> AppException:
     code = getattr(exc.orig, "sqlstate", None)
     if code == "23505":  # unique violation
          return ConflictError("Resource already exists")
     if code == "23503":  # foreign key violation
          return ConflictError("A related record does not exist, or this record is still in use")
     if code == "23502":  # not null violation
          return ValidationFailedError("A required field is missing")
     if code == "23514":  # check violation
          return ValidationFailedError("A field value is invalid")
     return ConflictError("Database integrity error")

@contextmanager
def db_error(db: Session) -> Iterable[None]:
     """
     Context manager for handling database errors.
     """
     try:
          yield
     except IntegrityError as exc:
          db.rollback()
          raise translate_integrity_error(exc) from exc


def ensure_ref(db: Session, model: type, obj_id: int, label: str):
     """Check that a record referenced in a request body exists."""
     obj = db.get(model, obj_id)
     if obj is None:
          raise ValidationFailedError(f"{label} does not exist!")
     return obj


class CRUDService(Generic[ModelT]):
     def __init__(self, repo: CRUDBase[ModelT], label: str, unique_fields: tuple[str, ...] = ()):
          self.repo = repo
          self.label = label
          self.unique_fields = unique_fields

     def list_items(self, db: Session, skip: int = 0, limit: int = 50, **filters: Any):
          return self.repo.get_many(db, skip, limit, **filters)

     def get(self, db: Session, obj_id: int) -> ModelT:
          obj = self.repo.get(db, obj_id)
          if obj is None:
               raise NotFoundError(self.label)
          return obj

     def check_unique(self, db: Session, values: dict, exclude_id: int | None = None) -> None:
          for field in self.unique_fields:
               val = values.get(field)
               if val is None:
                    continue
               existing = self.repo.get_by(db, **{field: val})
               if existing is not None and existing.id != exclude_id:
                    raise ConflictError(f"{self.label} with this {field} already exists")

     def create(self, db: Session, data: BaseModel | dict) -> ModelT:
          values = data.model_dump() if isinstance(data, BaseModel) else dict(data)
          self.check_unique(db, values)
          with db_error(db):
               return self.repo.create(db, values)

     def save(self, db: Session, obj: ModelT, values: dict) -> ModelT:
          self.check_unique(db, values, exclude_id=obj.id)
          with db_error(db):
               return self.repo.update(db, obj, values)

     def update(self, db: Session, obj_id: int, data: BaseModel) -> ModelT:
          obj = self.get(db, obj_id)
          return self.save(db, obj, data.model_dump(exclude_unset=True))

     def delete(self, db: Session, obj_id: int) -> None:
          obj = self.get(db, obj_id)
          with db_error(db):
               self.repo.delete(db, obj)