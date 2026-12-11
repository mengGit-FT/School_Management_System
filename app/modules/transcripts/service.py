from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.courses.models import Course
from app.modules.grades.calculator import calculate_gpa
from app.modules.grades.models import Grade
from app.modules.registrations.models import Registration
from app.modules.sections.models import Section
from app.modules.semesters.models import Semester
from app.modules.students.models import Student

PASS_POINT = Decimal("1.0")


def build_transcript(db: Session, student: Student) -> dict:
     rows = db.execute(
          select(Semester, Section, Course, Grade)
          .select_from(Grade)
          .join(Registration, Grade.registration_id == Registration.id)
          .join(Section, Registration.section_id == Section.id)
          .join(Course, Section.course_id == Course.id)
          .join(Semester, Section.semester_id == Semester.id)
          .where(Registration.student_id == student.id,
                    Grade.published_at.is_not(None),
                    Grade.grade_point.is_not(None))
          .order_by(Semester.start_date, Course.code)
     ).all()

     grouped: dict[int, dict] = {}
     all_results: list[tuple[Decimal, int]] = []

     for semester, section, course, grade in rows:
          block = grouped.setdefault(semester.id, {
               "semester_id": semester.id,
               "academic_year": semester.academic_year,
               "semester_name": semester.name,
               "courses": [],
               "results": [],
               "credits_earned": 0,
          })
          block["courses"].append({
               "course_code": course.code,
               "course_name": course.name,
               "section_code": section.section_code,
               "credits": course.credits,
               "letter_grade": grade.letter_grade,
               "grade_point": grade.grade_point,
          })
          block["results"].append((grade.grade_point, course.credits))
          if grade.grade_point >= PASS_POINT:
               block["credits_earned"] += course.credits
          all_results.append((grade.grade_point, course.credits))

     semesters = []
     for block in grouped.values():
          results = block.pop("results")
          block["credits_attempted"] = sum(c for _, c in results)
          block["gpa"] = calculate_gpa(results)
          semesters.append(block)

     return {
          "student_id": student.id,
          "student_code": student.student_code,
          "full_name": f"{student.first_name} {student.last_name}",
          "program": student.program.name,
          "semesters": semesters,
          "total_credits_earned": sum(s["credits_earned"] for s in semesters),
          "cgpa": calculate_gpa(all_results),
     }