from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.modules.users.schemas import UserCreate, UserRead, validate_strong_password


class RegisterRequest(UserCreate):
     pass


class LoginRequest(BaseModel):
     model_config = ConfigDict(
          json_schema_extra={
               "example": {
                    "identifier": "siekhorn",
                    "password": "YourPassword123",
               }
          }
     )

     identifier: str = Field(min_length=1, description="Username or email")
     password: str = Field(min_length=1, max_length=128)

     @field_validator("identifier")
     @classmethod
     def normalize_identifier(cls, v: str) -> str:
          cleaned = v.strip().lower()
          if not cleaned:
               raise ValueError("Username or email is required")
          return cleaned


class TokenResponse(BaseModel):
     access_token: str
     token_type: str = "bearer"
     user: UserRead


class OAuth2TokenResponse(BaseModel):
     access_token: str
     token_type: str = "bearer"


class ForgotPasswordRequest(BaseModel):
     email: EmailStr

     @field_validator("email")
     @classmethod
     def normalize_email(cls, v: str) -> str:
          return v.strip().lower()


class ForgotPasswordResponse(BaseModel):
     message: str
     expires_in_minutes: int
     debug_otp: str | None = None


class VerifyOTPRequest(BaseModel):
     email: EmailStr
     otp: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")

     @field_validator("email")
     @classmethod
     def normalize_email(cls, v: str) -> str:
          return v.strip().lower()


class VerifyOTPResponse(BaseModel):
     message: str
     valid: bool


class ResetPasswordRequest(BaseModel):
     email: EmailStr
     otp: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")
     new_password: str = Field(min_length=8, max_length=128)

     @field_validator("email")
     @classmethod
     def normalize_email(cls, v: str) -> str:
          return v.strip().lower()

     @field_validator("new_password")
     @classmethod
     def strong_password(cls, v: str) -> str:
          return validate_strong_password(v)


class MessageResponse(BaseModel):
     message: str
