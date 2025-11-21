import datetime
import enum

from sqlalchemy import Integer, String, Text, Enum, Boolean, ForeignKey, DateTime, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.repository.base import Base


class ProductType(enum.Enum):
    CONSUMABLE = 'consumable'
    PERMANENT = 'permanent'


class Product(Base):
    __tablename__ = 'products'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    type: Mapped[ProductType] = mapped_column(Enum(ProductType, name='product_type'))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    transactions = relationship('Transaction')


class Inventory(Base):
    __tablename__ = 'inventory'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', name='inventory_fk_1', ondelete='CASCADE'),
                                         nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id', name='inventory_fk_2', ondelete='CASCADE'),
                                            nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=True)
    purchased_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, default=datetime.datetime.utcnow)

    product = relationship('Product')

    __table_args__ = (
        CheckConstraint("quantity >= 0", name="ck_quantity_min_0"),
    )

class TransactionStatus(enum.Enum):
    PENDING = 'pending'
    COMPLETED = 'completed'
    FAILED = 'failed'


class Transaction(Base):
    __tablename__ = 'transactions'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # можно и BigInt
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', name='transaction_fk_1', ondelete='RESTRICT'),
                                         nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id', name='transaction_fk_2', ondelete='RESTRICT'),
                                            nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[TransactionStatus] = mapped_column(Enum(TransactionStatus, name='transaction_status'),
                                                      nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, default=datetime.datetime.utcnow)
