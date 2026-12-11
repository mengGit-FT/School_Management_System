from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr

class StudentCreate(BaseModel):
     first_name: str
     last_name: str
     email: EmailStr
     birth_date: date | None = None
     
class StudentRead(StudentCreate):
     model_config = ConfigDict(from_attributes=True)
     id: int