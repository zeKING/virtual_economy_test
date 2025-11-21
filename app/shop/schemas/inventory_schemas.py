import datetime

from pydantic import BaseModel

from app.shop.schemas.product_schemas import SProduct


class SInventory(BaseModel):
    id: int
    product: SProduct
    quantity: int | None
    purchased_at: datetime.datetime
