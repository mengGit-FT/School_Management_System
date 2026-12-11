from app.db.session import Base  # noqa: F401

from app.modules.users.models import Users  # noqa: F401
from app.modules.auth.models import PasswordResetOTP  # noqa: F401
from app.modules.students.models import Student  # noqa: F401
from app.modules.classrooms.models import Room  # noqa: F401

# TODO: uncomment these models as their modules are implemented
# from app.modules.auth.models import RefreshToken  # noqa: F401
# from app.modules.faculties.models import Faculty  # noqa: F401
# from app.modules.departments.models import Department  # noqa: F401
# from app.modules.programs.models import Program, ProgramCourse  # noqa: F401
# from app.modules.courses.models import Course, course_prerequisites  # noqa: F401
# from app.modules.lecturers.models import Lecturer  # noqa: F401
# from app.modules.semesters.models import Semester  # noqa: F401
# from app.modules.sections.models import Section  # noqa: F401
# from app.modules.timetable.models import TimetableSlot  # noqa: F401
# from app.modules.registrations.models import Registration  # noqa: F401
# from app.modules.grades.models import Grade  # noqa: F401
# from app.modules.attendance.models import Attendance  # noqa: F401
# from app.modules.tuition.models import Invoice, Payment  # noqa: F401
# from app.modules.audit.models import AuditLog  # noqa: F401