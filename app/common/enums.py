from enum import Enum


class Role(str, Enum):
     ADMIN = "admin"            # full control
     REGISTRAR = "registrar"  # semesters, sections, registrations, transcripts
     LECTURER = "lecturer"     # university: own sections, grades, attendance
     TEACHER = "teacher"       # school: own classes, grades, attendance
     STUDENT = "student"       # own data only
     PARENT = "parent"          # school level: their children's data
     FINANCE = "finance"       # tuition and payments


class Gender(str, Enum):
     MALE = "male"
     FEMALE = "female"
     OTHER = "other"


class DegreeLevel(str, Enum):
     DIPLOMA = "diploma"
     BACHELOR = "bachelor"
     MASTER = "master"
     DOCTORATE = "doctorate"


class StudentStatus(str, Enum):
     ACTIVE = "active"
     SUSPENDED = "suspended"
     GRADUATED = "graduated"
     WITHDRAWN = "withdrawn"


class RoomType(str, Enum):
     LECTURE = "lecture"
     LAB = "lab"
     SEMINAR = "seminar"


class Weekday(str, Enum):
     MON = "mon"
     TUE = "tue"
     WED = "wed"
     THU = "thu"
     FRI = "fri"
     SAT = "sat"
     SUN = "sun"


class RegistrationStatus(str, Enum):
     REGISTERED = "registered"
     DROPPED = "dropped"
     COMPLETED = "completed"


class AttendanceStatus(str, Enum):
     PRESENT = "present"
     ABSENT = "absent"
     LATE = "late"
     EXCUSED = "excused"


class InvoiceStatus(str, Enum):
     UNPAID = "unpaid"
     PARTIAL = "partial"
     PAID = "paid"
     CANCELLED = "cancelled"


class PaymentMethod(str, Enum):
     CASH = "cash"
     BANK_TRANSFER = "bank_transfer"
     CARD = "card"
     ONLINE = "online"