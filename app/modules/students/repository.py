from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Student
from .schemas import StudentCreate


def get_all(db: Session, skip: int = 0, limit: int = 50):
     return list(db.scalars(select(Student).offset(skip).limit(limit)).all())

def get_student_by_email(db: Session, email: str):
     return db.scalar(select(Student).where(Student.email == email))

def get_student_by_id(db: Session, student_id: int):
     return db.get(Student, student_id)

def get_student_by_name(db: Session, name: str):
     pattern = f"%{name.strip()}%"
     return list(
          db.scalars(
               select(Student).where(
                    (Student.first_name.ilike(pattern))
                    | (Student.last_name.ilike(pattern))
               )
          ).all()
     )

def create(db: Session, data: StudentCreate):
     student = Student(**data.model_dump())
     db.add(student)
     db.commit()
     db.refresh(student)
     
     return student

def delete(db: Session, student: Student):
     db.delete(student)
     db.commit()