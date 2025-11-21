import datetime
import enum

from sqlalchemy.orm import Mapped, mapped_column

from app.repository.base import Base
from sqlalchemy import Column, String, DateTime, Integer, Enum, Text, Boolean, ForeignKey


class Role(enum.Enum):
    USER = 'user'
    ADMIN = 'admin'


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(Text, nullable=False)

    balance: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    role: Mapped[Role] = mapped_column(Enum(Role, name='role'), nullable=False, default=Role.USER)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow,
                                                          onupdate=datetime.datetime.utcnow, nullable=False)

    def __str__(self):
        return f"{self.username}"


class UserAddFundsTransaction(Base):
    __tablename__ = 'user_add_funds_transactions'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', name='user_add_funds_transaction_fk_1',
                                                    ondelete='RESTRICT'), nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    created_user_id: Mapped[int] = mapped_column(ForeignKey('users.id', name='user_add_funds_transaction_fk_2',
                                                 ondelete='RESTRICT'), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow, nullable=False)
