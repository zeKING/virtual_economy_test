from app.repository.base import BaseRepository
from app.users.models import User, UserAddFundsTransaction


class UserRepository(BaseRepository):
    model = User


class UserAddFundsTransactionRepository(BaseRepository):
    model = UserAddFundsTransaction
