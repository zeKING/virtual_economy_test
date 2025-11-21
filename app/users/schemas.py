import datetime
from typing import List

from pydantic import BaseModel, field_validator, Field, ConfigDict

from app.repository.schemas import SBasePaginatedResponse
from app.shop.schemas.inventory_schemas import SInventory
from app.users.models import Role


class SCurrentUser(BaseModel):
    id: int
    username: str
    email: str

    role: Role
    balance: int
    is_active: bool

    created_at: datetime.datetime
    updated_at: datetime.datetime
    model_config = ConfigDict(from_attributes=True)


class SUserToken(BaseModel):
    access_token: str


class SUserLogin(BaseModel):
    email: str
    password: str


class SUserRegister(BaseModel):
    username: str
    email: str = Field(pattern=r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
    password: str


class SUserLoginResponse(BaseModel):
    access_token: str
    user: SCurrentUser


class SUser(BaseModel):
    id: int
    username: str

    is_active: bool

    created_at: datetime.datetime
    updated_at: datetime.datetime


class SUserDetail(SUser):
    balance: int
    role: str
    email: str


class SUserPaginated(SBasePaginatedResponse):
    data: List[SUser]


class SUserInventory(BaseModel):
    inventory: List[SInventory]


class SUserAddFunds(BaseModel):
    amount: int

    @field_validator('amount')
    def validate_amount(cls, value):
        if value < 0:
            raise ValueError("Сумма должна быть больше 0")
        limit = 10000
        if value > limit:
            raise ValueError(f"Сумма пополнения должна не превышать {limit}")
        return value
