import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

logger = logging.getLogger(__name__)


class AppException(Exception):
     """Base class for all business-rule errors."""

     status_code: int = status.HTTP_400_BAD_REQUEST
     code: str = "bad_request"

     def __init__(self, message: str = "Bad request"):
          self.message = message
          super().__init__(message)


class NotFoundError(AppException):
     status_code = status.HTTP_404_NOT_FOUND
     code = "not_found"

     def __init__(self, resource: str = "Resource"):
          super().__init__(f"{resource} not found")


class ConflictError(AppException):
     status_code = status.HTTP_409_CONFLICT
     code = "conflict"

     def __init__(self, message: str = "Resource already exists"):
          super().__init__(message)


class UnauthorizedError(AppException):
     status_code = status.HTTP_401_UNAUTHORIZED
     code = "unauthorized"

     def __init__(self, message: str = "Invalid credentials"):
          super().__init__(message)


class ForbiddenError(AppException):
     status_code = status.HTTP_403_FORBIDDEN
     code = "forbidden"

     def __init__(self, message: str = "You do not have permission"):
          super().__init__(message)


class ValidationFailedError(AppException):
     status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
     code = "validation_failed"


def _error_body(code: str, message: str) -> dict:
     return {"error": {"code": code, "message": message}}


def register_exception_handlers(app: FastAPI) -> None:
     @app.exception_handler(AppException)
     async def app_exception_handler(request: Request, exc: AppException):
          headers = (
               {"WWW-Authenticate": "Bearer"}
               if exc.status_code == status.HTTP_401_UNAUTHORIZED
               else None
          )
          return JSONResponse(
               status_code=exc.status_code,
               content=_error_body(exc.code, exc.message),
               headers=headers,
          )

     @app.exception_handler(IntegrityError)
     async def integrity_error_handler(request: Request, exc: IntegrityError):
          logger.warning("Integrity error: %s", exc)
          return JSONResponse(
               status_code=status.HTTP_409_CONFLICT,
               content=_error_body("conflict", "Data conflicts with an existing record"),
          )

     @app.exception_handler(SQLAlchemyError)
     async def database_error_handler(request: Request, exc: SQLAlchemyError):
          logger.exception("Database error")
          return JSONResponse(
               status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
               content=_error_body("database_error", "A database error occurred"),
          )

     @app.exception_handler(Exception)
     async def unhandled_exception_handler(request: Request, exc: Exception):
          logger.exception("Unhandled error")
          return JSONResponse(
               status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
               content=_error_body("internal_error", "Internal server error"),
          )