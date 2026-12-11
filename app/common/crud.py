from typing import Any, Generic, TypeVar
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import Base

ModelT = TypeVar("ModelT", bound=Base)

class CRUDBase(Generic[ModelT]):
     def __init__(self, model: type[ModelT]):
          self.model = model
          
     def get(self, db: Session, obj_id: int) -> ModelT | None:
          return db.get(self.model, obj_id)
     
     def get_by(self, db: Session, **filters: Any) ->ModelT | None:
          return db.scalar(select(self.model).filter_by(**filters))
     
     def get_many(self, db: Session, skip: int = 0, limit: int = 50, **filters: Any):
          filters = {k: v for k, v in filters.items() if v is not None}
          stmt = select(self.model).filter_by(**filters).order_by(self.model.id).offset(skip).limit(min(limit, 100))
          
          return list(db.scalars(stmt).all())
     
     def create(self, db: Session, value: dict) -> ModelT:
          obj = self.model(**value)
          db.add(obj)
          db.commit()
          db.refresh(obj)
          
          return obj
     
     def update(self, db: Session, obj: ModelT, values: dict) -> ModelT:
          for key, val in values.items():
               setattr(obj, key, val)
          db.commit()
          db.refresh(obj)
          return obj
          
     def delete(self, db: Session, obj: ModelT) -> None:
          db.delete(obj)
          db.commit()