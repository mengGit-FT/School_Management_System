from decimal import Decimal

from app.common.schemas import ORMModel


class TranscriptCourse(ORMModel):
     course_code: str
     course_name: str
     section_code: str
     credits: int
     letter_grade: str | None
     grade_point: Decimal | None


class TranscriptSemester(ORMModel):
     semester_id: int
     academic_year: str
     semester_name: str
     courses: list[TranscriptCourse]
     credits_attempted: int
     credits_earned: int
     gpa: Decimal


class Transcript(ORMModel):
     student_id: int
     student_code: str
     full_name: str
     program: str
     semesters: list[TranscriptSemester]
     total_credits_earned: int
     cgpa: Decimal