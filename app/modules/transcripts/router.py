from fastapi import APIRouter, Depends

from app.common.dependencies import CurrentUser, DbSession, require_roles
from app.common.enums import Role
from app.modules.students.service import crud as students_crud
from app.modules.students.service import get_me

from . import service
from .schemas import Transcript

router = APIRouter(prefix="/transcripts", tags=["Transcripts"])


@router.get("/me", response_model=Transcript)     # must stay above /{student_id}
def my_transcript(db: DbSession, user: CurrentUser):
     return service.build_transcript(db, get_me(db, user))


@router.get("/{student_id}", response_model=Transcript,
          dependencies=[Depends(require_roles(Role.REGISTRAR))])
def student_transcript(db: DbSession, student_id: int):
     return service.build_transcript(db, students_crud.get(db, student_id))