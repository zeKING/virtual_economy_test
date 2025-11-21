from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.tools import get_paginated_data
from app.shop.models import Inventory, Product
from app.shop.repositories import InventoryRepository


class InventoryService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_inventory(self, user_id: int, order_by: str):
        if order_by == 'name':
            order_by = [Product.name]
        elif order_by == 'quantity':
            order_by = [Inventory.quantity.desc(), Product.name]
        else:
            order_by = []
        inventory_repo = InventoryRepository(self.session)

        inventory = await inventory_repo.get_all(filter=Inventory.user_id == user_id,
                                                 order_by=order_by,
                                                 join_with=['product'],
                                                 joinedload_with=['product'])

        return {'inventory': inventory}
