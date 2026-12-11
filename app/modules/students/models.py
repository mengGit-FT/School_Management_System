from datetime import datetime, date
from sqlalchemy import Date, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base

class Student(Base):
     __tablename__ = "students"
     
     id: Mapped[int] = mapped_column(primary_key=True, index=True)
     first_name: Mapped[str] = mapped_column(String(50), nullable=False)
     last_name: Mapped[str] = mapped_column(String(50), nullable=False)
     email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
     birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
     
     create_at: Mapped[datetime] = mapped_column(server_default=func.now())
     