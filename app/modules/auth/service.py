from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import logging
import smtplib

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AppException, ForbiddenError, UnauthorizedError
from app.core.security import (
     create_access_token,
     generate_otp,
     hash_otp,
     hash_password,
     verify_otp,
     verify_password,
)
from app.modules.users import repository as user_repo
from app.modules.users import service as user_service
from app.modules.users.models import Users

from . import repository as otp_repo
from .models import PasswordResetOTP
from .schemas import RegisterRequest

logger = logging.getLogger(__name__)


def _build_token_response(user: Users) -> dict:
     token = create_access_token(
          subject=user.id,
          extra_claims={"role": user.role.value, "username": user.username},
     )
     return {
          "access_token": token,
          "token_type": "bearer",
          "user": user,
     }


def register(db: Session, data: RegisterRequest) -> dict:
     user = user_service.create_user(db, data)
     return _build_token_response(user)


def authenticate_user(db: Session, identifier: str, password: str) -> Users:
     normalized = identifier.strip().lower()
     if "@" in normalized:
          user = user_repo.get_user_by_email(db, normalized)
     else:
          user = user_repo.get_user_by_username(db, normalized)

     if not user or not verify_password(password, user.password_hash):
          raise UnauthorizedError("Invalid credentials")
     if not user.is_active:
          raise ForbiddenError("Inactive user account")
     return user


def login(db: Session, identifier: str, password: str) -> dict:
     user = authenticate_user(db, identifier, password)
     return _build_token_response(user)


def _send_otp_email(to_email: str, otp: str) -> bool:
     if not (settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD):
          logger.info("SMTP not configured; password reset OTP for %s is %s", to_email, otp)
          return False

     msg = EmailMessage()
     msg["Subject"] = "Password Reset OTP"
     msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
     msg["To"] = to_email
     msg.set_content(
          f"Your password reset OTP code is: {otp}\n"
          f"This code will expire in {settings.OTP_EXPIRE_MINUTES} minutes."
     )
     with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
          server.starttls()
          server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
          server.send_message(msg)
     return True


def forgot_password(db: Session, email: str) -> dict:
     user = user_repo.get_user_by_email(db, email)
     generic_message = "If an account with that email exists, an OTP has been sent."

     if not user or not user.is_active:
          return {
               "message": generic_message,
               "expires_in_minutes": settings.OTP_EXPIRE_MINUTES,
               "debug_otp": None,
          }

     otp_repo.invalidate_active_otps(db, user.id)
     otp = generate_otp(6)
     expires_at = datetime.now(timezone.utc) + timedelta(
          minutes=settings.OTP_EXPIRE_MINUTES
     )
     otp_repo.create_otp(
          db,
          user_id=user.id,
          otp_hash=hash_otp(otp),
          expires_at=expires_at,
     )

     sent = False
     try:
          sent = _send_otp_email(user.email, otp)
     except Exception:
          logger.exception("Failed to send OTP email to %s", user.email)

     return {
          "message": generic_message,
          "expires_in_minutes": settings.OTP_EXPIRE_MINUTES,
          "debug_otp": otp if (settings.DEBUG and not sent) else None,
     }


def _validate_user_otp(
     db: Session, email: str, otp: str
) -> tuple[Users, PasswordResetOTP]:
     user = user_repo.get_user_by_email(db, email)
     if not user or not user.is_active:
          raise AppException("Invalid or expired OTP")

     record = otp_repo.get_latest_active_otp(db, user.id)
     if not record:
          raise AppException("Invalid or expired OTP")

     now = datetime.now(timezone.utc)
     expires_at = (
          record.expires_at
          if record.expires_at.tzinfo is not None
          else record.expires_at.replace(tzinfo=timezone.utc)
     )
     if expires_at < now or record.attempts >= settings.OTP_MAX_ATTEMPTS:
          otp_repo.mark_otp_used(db, record)
          raise AppException("Invalid or expired OTP")

     if not verify_otp(otp, record.otp_hash):
          otp_repo.increment_otp_attempts(db, record, settings.OTP_MAX_ATTEMPTS)
          raise AppException("Invalid or expired OTP")

     return user, record


def verify_reset_otp(db: Session, email: str, otp: str) -> dict:
     _validate_user_otp(db, email, otp)
     return {"message": "OTP verified successfully", "valid": True}


def reset_password(db: Session, email: str, otp: str, new_password: str) -> dict:
     user, record = _validate_user_otp(db, email, otp)
     user.password_hash = hash_password(new_password)
     record.is_used = True
     otp_repo.invalidate_active_otps(db, user.id)
     db.commit()
     return {"message": "Password has been reset successfully"}
