from typing import Callable

import pytest
from sqlalchemy import and_

from app.shop.models import Inventory
from app.shop.repositories import ProductRepository, InventoryRepository
from app.users.models import Role
from app.users.schemas import SUserInventory


@pytest.mark.asyncio
async def test_inventory(client, session, generate_headers: Callable, products_data):

    user_headers = await generate_headers(Role.USER, session)
    user = client.get('/users/me', headers=user_headers).json()

    product_repo = ProductRepository(session)
    p1 = await product_repo.create(**products_data[0])  # consumable

    # Создался инвентаря с товаром
    inventory_repo = InventoryRepository(session)
    await inventory_repo.create(product_id=p1.id, user_id=user['id'], quantity=1)

    user_inventory = client.get(f"/users/{user['id']}/inventory", headers=user_headers)
    assert user_inventory.status_code == 200
    assert SUserInventory.model_validate(user_inventory.json())
