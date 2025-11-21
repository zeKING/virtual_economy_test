from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_session
from app.users.repositories import UserRepository
from app.users.services.auth_service import AuthService
from app.users.models import User, Role
from fastapi import Request, Depends
from jose import jwt, JWTError

from app.config import settings
from app.users.exceptions import (
    TokenExpiredException,
    IncorrectTokenException,
    TokenAbsentException
)
from app.exceptions import PermissionDeniedException, RecordNotFoundException
from functools import wraps

from app.users.services.user_service import UserService


def get_token(request: Request = None):
    token = request.cookies.get("access_token")
    if not token:
        token = request.headers.get("Authorization")
        if not token:
            raise TokenAbsentException
    return token


async def get_current_user(token: str = Depends(get_token), session: AsyncSession = Depends(get_session)):
    try:
        payload = jwt.decode(token, settings.KEY, settings.ALGORITHM)
    except JWTError:
        raise IncorrectTokenException
    token_type = payload.get('type')
    if token_type != 'access':
        raise IncorrectTokenException
    expire: str = payload.get("exp")
    if (not expire) or (int(expire) < datetime.utcnow().timestamp()):
        raise TokenExpiredException
    user_id: str = payload.get("sub")
    if not user_id:
        raise RecordNotFoundException(User)
    user_repo = UserRepository(session)
    user = await user_repo.find_by_id(int(user_id))

    if not user:
        raise RecordNotFoundException(User)

    return user


def allow_roles(*roles: Role):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user = kwargs['user']
            if user.role not in roles:
                raise PermissionDeniedException

            return await func(*args, **kwargs)

        return wrapper

    return decorator


async def get_user_service(session=Depends(get_session)):
    return UserService(session)


async def get_auth_service(session=Depends(get_session)):
    return AuthService(session)
