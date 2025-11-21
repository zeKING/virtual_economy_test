from fastapi import HTTPException, status

TokenExpiredException = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is expired")
TokenAbsentException = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is absent")
IncorrectTokenException = HTTPException(status_code=401, detail="Incorrect token format")
