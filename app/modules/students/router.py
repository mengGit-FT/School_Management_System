from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from . import repository as repo
from . import service
from .schemas import StudentCreate, StudentRead

router = APIRouter(prefix="/students", tags=["Students CURD Operation"])

@router.get("/", response_model=list[StudentRead])
def list_student(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
     return repo.get_all(db, skip=skip, limit=limit)

@router.get("/by-name/{name}", response_model=list[StudentRead])
def get_student_by_name(name: str, db: Session = Depends(get_db)):
     return repo.get_student_by_name(db, name)

@router.get("/{student_id}", response_model=StudentRead)
def get_student_by_id(student_id: int, db: Session = Depends(get_db)):
     return service.get_student(db, student_id)

@router.post("/", response_model=StudentRead, status_code=status.HTTP_201_CREATED)
def create_student(data: StudentCreate, db: Session = Depends(get_db)):
     return service.create_student(db, data)

@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int, db: Session = Depends(get_db)):
     service.delete_student(db, student_id)