from fastapi import HTTPException
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class CustomHTTPException(HTTPException):
    def __call__(self, cls: DeclarativeBase | None = None):
        if cls is not None and settings.DEBUG:
            obj = CustomHTTPException(self.status_code, self.detail)
            obj.detail = f"{self.detail}. {cls.__name__}"
            return obj
        return self


RecordNotFoundException = CustomHTTPException(status_code=404, detail="Record not found")
RecordAlreadyExistsException = CustomHTTPException(status_code=409, detail="Record already exists")

PermissionDeniedException = HTTPException(status_code=403, detail="Permission denied")
