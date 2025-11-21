from fastapi import HTTPException
from fastapi_cache import FastAPICache
from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.tools import get_paginated_data
from app.shop.models import Product, Inventory, ProductType, TransactionStatus
from app.shop.repositories import ProductRepository, InventoryRepository, TransactionRepository
from app.users.models import User
from app.users.repositories import UserRepository


class ProductService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_products(self, page, limit):
        return await get_paginated_data(ProductRepository(self.session), page, limit, order_by=[Product.name])

    async def purchase_product(self, product_id: int, user: User):
        product_repo = ProductRepository(self.session)
        product: Product = await product_repo.find_by_id_or_fail(record_id=product_id)

        # Не сделал в валидаторах, т.к. присутствует бизнес-логика

        if product.price > user.balance:
            raise HTTPException(status_code=400, detail='Недостаточно средств на балансе')

        user_repo = UserRepository(self.session)
        await user_repo.update(record_id=user.id, balance=user.balance - product.price)

        inventory_repo = InventoryRepository(self.session)
        inventory: Inventory = await inventory_repo.find_one_or_none(
            filter=and_(Inventory.product_id == product.id, Inventory.user_id == user.id))

        if inventory is not None:
            if product.type == ProductType.CONSUMABLE:
                inventory = await inventory_repo.update(record_id=inventory.id, quantity=inventory.quantity + 1)
            else:
                raise HTTPException(status_code=409, detail='Данный товар уже был приобретен')
        else:
            if product.type == ProductType.CONSUMABLE:
                quantity = 1
            else:
                quantity = None
            inventory = await inventory_repo.create(product_id=product.id, user_id=user.id, quantity=quantity)

        transaction_repo = TransactionRepository(self.session)
        await transaction_repo.create(product_id=product.id, user_id=user.id, amount=product.price,
                                      status=TransactionStatus.COMPLETED)
        # Все транзакционно
        await self.session.commit()

        await FastAPICache.clear(namespace=f'user_inventory:{user.id}')

        inventory = await inventory_repo.find_by_id(record_id=inventory.id, joinedload_with=['product'])
        return inventory

    async def use_product(self, product_id, user):
        inventory_repo = InventoryRepository(self.session)

        inventory = await inventory_repo.find_one_or_fail(and_(Inventory.product_id == product_id,
                                                               Inventory.user_id == user.id),
                                                          joinedload_with=['product'])

        if inventory.product.type == ProductType.PERMANENT:
            raise HTTPException(status_code=400, detail='Постоянные товары использовать невозможно')

        if inventory.quantity == 0:
            raise HTTPException(status_code=400, detail="Недостаточное количество товара в инвентаре")

        await inventory_repo.update(record_id=inventory.id, quantity=inventory.quantity - 1)

        await self.session.commit()

        await FastAPICache.clear(namespace=f'user_inventory:{user.id}')

        inventory = await inventory_repo.find_by_id(record_id=inventory.id, joinedload_with=['product'])
        return inventory
