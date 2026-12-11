from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from . import repository as repo
from .schemas import StudentCreate

def create_student(db: Session, data: StudentCreate):
     if repo.get_student_by_email(db, data.email):
          raise HTTPException(status.HTTP_409_CONFLICT, "Email is already register!")
     return repo.create(db, data)

def get_student(db: Session, student_id: int):
     student = repo.get_student_by_id(db, student_id)
     if not student:
          raise HTTPException(status.HTTP_404_NOT_FOUND, "Student Not Found!")
     return student

def delete_student(db: Session, student_id: int):
     repo.delete(db, get_student(db, student_id))