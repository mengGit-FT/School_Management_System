from sqlalchemy import Enum as SAEnum


def enum_col(enum_cls, length: int = 20) -> SAEnum:
     """Store enum values as VARCHAR, using the lowercase values."""
     return SAEnum(
          enum_cls,
          native_enum=False,
          length=length,
          values_callable=lambda e: [m.value for m in e],
          validate_strings=True,
     )