import datetime
from typing import List

from pydantic import BaseModel

from app.repository.schemas import SBasePaginatedResponse


class SProduct(BaseModel):
    id: int
    name: str
    description: str
    price: int
    is_active: bool


class SProductPaginated(SBasePaginatedResponse):
    data: List[SProduct]
