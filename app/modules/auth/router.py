from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.common.dependencies import get_current_active_user
from app.db.session import get_db
from app.modules.users.models import Users
from app.modules.users.schemas import UserRead

from . import service
from .schemas import (
     ForgotPasswordRequest,
     ForgotPasswordResponse,
     LoginRequest,
     MessageResponse,
     OAuth2TokenResponse,
     RegisterRequest,
     ResetPasswordRequest,
     TokenResponse,
     VerifyOTPRequest,
     VerifyOTPResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
     return service.register(db, data)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
     assert data.identifier is not None
     return service.login(db, data.identifier, data.password)


@router.post("/token", response_model=OAuth2TokenResponse)
def login_oauth2(
     form_data: OAuth2PasswordRequestForm = Depends(),
     db: Session = Depends(get_db),
):
     result = service.login(db, form_data.username, form_data.password)
     return {
          "access_token": result["access_token"],
          "token_type": result["token_type"],
     }


@router.get("/me", response_model=UserRead)
def get_me(current_user: Users = Depends(get_current_active_user)):
     return current_user


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(data: ForgotPasswordRequest, db: Session = Depends(get_db)):
     return service.forgot_password(db, data.email)


@router.post("/verify-otp", response_model=VerifyOTPResponse)
def verify_otp(data: VerifyOTPRequest, db: Session = Depends(get_db)):
     return service.verify_reset_otp(db, data.email, data.otp)


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
     return service.reset_password(db, data.email, data.otp, data.new_password)
