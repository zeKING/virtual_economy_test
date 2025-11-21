from typing import List

from pydantic import BaseModel

from app.shop.schemas.product_schemas import SProduct


class SPopularProduct(BaseModel):
    product: SProduct
    purchases_count: int


class SPopularProducts(BaseModel):
    products: List[SPopularProduct]
