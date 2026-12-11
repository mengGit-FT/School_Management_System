from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from .models import PasswordResetOTP


def invalidate_active_otps(db: Session, user_id: int) -> None:
     db.execute(
          update(PasswordResetOTP)
          .where(PasswordResetOTP.user_id == user_id, PasswordResetOTP.is_used.is_(False))
          .values(is_used=True)
     )


def create_otp(
     db: Session,
     user_id: int,
     otp_hash: str,
     expires_at: datetime,
) -> PasswordResetOTP:
     record = PasswordResetOTP(
          user_id=user_id,
          otp_hash=otp_hash,
          expires_at=expires_at,
     )
     db.add(record)
     db.commit()
     db.refresh(record)
     return record


def get_latest_active_otp(db: Session, user_id: int) -> PasswordResetOTP | None:
     return db.scalar(
          select(PasswordResetOTP)
          .where(
               PasswordResetOTP.user_id == user_id,
               PasswordResetOTP.is_used.is_(False),
          )
          .order_by(PasswordResetOTP.created_at.desc(), PasswordResetOTP.id.desc())
     )


def increment_otp_attempts(
     db: Session,
     otp_record: PasswordResetOTP,
     max_attempts: int,
) -> PasswordResetOTP:
     otp_record.attempts += 1
     if otp_record.attempts >= max_attempts:
          otp_record.is_used = True
     db.commit()
     db.refresh(otp_record)
     return otp_record


def mark_otp_used(db: Session, otp_record: PasswordResetOTP) -> None:
     otp_record.is_used = True
     db.commit()
