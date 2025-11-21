from asyncpg import UniqueViolationError
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.database import async_session
from app.repository.tools import get_paginated_data
from app.users.services.auth_service import AuthService

from app.users.models import User, UserAddFundsTransaction
from app.users.repositories import UserRepository, UserAddFundsTransactionRepository


class UserService:
    def __init__(self, session):
        self.session = session

    async def get_users(self, page: int, limit: int):
        return await get_paginated_data(UserRepository(self.session), page, limit, order_by=[User.username])

    async def register(self, data: dict) -> User:
        user_repo = UserRepository(self.session)
        username = data.pop('username')
        existing_user = await user_repo.find_one_or_none(User.username == username)
        if existing_user:
            raise HTTPException(status_code=409, detail='Данное имя пользователя уже используется')

        email = data.pop('email')
        existing_user = await user_repo.find_one_or_none(User.email == email)
        if existing_user:
            raise HTTPException(status_code=409, detail='Данная электронная почта уже используется')

        hashed_password = AuthService.get_hashed_password(data.pop('password'))

        user = await user_repo.create(username=username, password=hashed_password, email=email, **data)
        await self.session.commit()

        return user

    async def create_user(self, data: dict) -> User:
        user_repo = UserRepository(self.session)

        existing_user = await user_repo.find_one_or_none(User.username == data['username'])
        if existing_user:
            raise HTTPException(status_code=409, detail='Данное имя пользователя уже используется')

        existing_user = await user_repo.find_one_or_none(filter=User.email == data['email'])
        if existing_user is not None:
            raise HTTPException(status_code=409, detail='Данная электронная почта уже используется')

        password = data.pop('password')
        hashed_password = AuthService.get_hashed_password(password)
        user = await user_repo.create(**data, password=hashed_password)
        await self.session.commit()

        return user

    async def get_user(self, user_id) -> User:
        user_repo = UserRepository(self.session)
        user = await user_repo.find_by_id_or_fail(user_id)
        return user

    async def add_funds_to_user(self, user_id: int, data: dict, idempotency_key: str, user: User):

        amount = data['amount']

        user_repo = UserRepository(self.session)
        user_to_add = await user_repo.find_by_id_or_fail(record_id=user_id)

        user_funds_repo = UserAddFundsTransactionRepository(self.session)
        user_add_funds_transaction = await user_funds_repo.find_one_or_none(
            filter=UserAddFundsTransaction.idempotency_key == idempotency_key
        )

        if user_add_funds_transaction is None:
            try:
                await user_funds_repo.create(user_id=user_id, amount=amount, idempotency_key=idempotency_key,
                                             created_user_id=user.id)
            except IntegrityError:
                raise HTTPException(status_code=409, detail='Пополнение уже выполнено')
            user_to_add = await user_repo.update(record_id=user_id, balance=user_to_add.balance + amount)

        else:
            raise HTTPException(status_code=409, detail='Пополнение уже выполнено')

        await self.session.commit()
        return user_to_add
