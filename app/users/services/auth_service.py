from datetime import datetime, timedelta

from fastapi import HTTPException
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.exceptions import RecordNotFoundException

from app.users.exceptions import IncorrectTokenException, TokenExpiredException
from app.users.models import User
from app.users.repositories import UserRepository

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def get_hashed_password(password: str) -> str:
        return password_context.hash(password)

    @staticmethod
    def verify_password(password: str, hashed_pass: str) -> bool:
        return password_context.verify(password, hashed_pass)

    @staticmethod
    def create_access_token(user_id: int) -> str:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode = {"exp": expire,
                     "sub": str(user_id),
                     "type": 'access'}
        encoded_jwt = jwt.encode(to_encode, settings.KEY, settings.ALGORITHM)
        return encoded_jwt

    @staticmethod
    def create_refresh_token(user_id: int) -> str:
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode = {"exp": expire,
                     "sub": str(user_id),
                     "type": 'refresh'}
        encoded_jwt = jwt.encode(to_encode, settings.KEY, settings.ALGORITHM)
        return encoded_jwt

    @staticmethod
    def refresh_access_token(refresh_token: str) -> str:
        try:
            payload = jwt.decode(refresh_token, settings.KEY, settings.ALGORITHM)
        except JWTError:
            raise IncorrectTokenException
        token_type = payload.get("type")
        if token_type != "refresh":
            raise IncorrectTokenException
        expire: str = payload.get("exp")
        if not expire or int(expire) < datetime.utcnow().timestamp():
            raise TokenExpiredException
        user_id: str = payload.get("sub")
        if not user_id:
            raise RecordNotFoundException(User)

        return AuthService.create_access_token(int(user_id))

    async def authenticate_user(self, email: str, password: str):
        user_repo = UserRepository(self.session)
        user = await user_repo.find_one_or_none(User.email == email)

        if not user or not AuthService.verify_password(password, user.password):
            raise HTTPException(status_code=401, detail="Неверное имя пользователя или пароль")

        return user
