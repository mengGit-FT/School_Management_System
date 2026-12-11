from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.classrooms.router import router as classroom_router
from app.modules.students.router import router as student_router
from app.modules.users.router import router as user_router

# TODO: enable once courses/sections/semesters/registrations/grades are implemented
# from app.modules.transcripts.router import router as transcripts_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(classroom_router)
api_router.include_router(student_router)
api_router.include_router(user_router)
# api_router.include_router(transcripts_router)
