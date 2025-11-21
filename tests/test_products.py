import uuid
from typing import Callable

import pytest
from sqlalchemy import and_

from app.shop.models import ProductType, Inventory, Transaction
from app.shop.repositories import ProductRepository, TransactionRepository, InventoryRepository
from app.shop.schemas.inventory_schemas import SInventory
from app.shop.schemas.product_schemas import SProductPaginated
from app.users.models import Role
from app.users.repositories import UserRepository
from app.users.schemas import SUserDetail


@pytest.mark.asyncio
async def test_products_with_purchase_and_use(client, session, generate_headers: Callable, products_data):

    user_headers = await generate_headers(Role.USER, session)
    admin_headers = await generate_headers(Role.ADMIN, session)

    product_repo = ProductRepository(session)

    p1 = await product_repo.create(**products_data[0])  # consumable
    p2 = await product_repo.create(**products_data[1])  # permanent
    await session.commit()

    products_response = client.get("/products?page=1&limit=10", headers=user_headers)
    assert products_response.status_code == 200
    assert SProductPaginated.model_validate(products_response.json())
    assert len(products_response.json()['data']) == 2

    user = client.get('/users/me', headers=user_headers).json()

    # Пополнение баланса
    amount = 1000
    idem_key = uuid.uuid4().hex
    add_funds = client.post(f"/users/{user['id']}/add-funds",
                            json={'amount': amount},
                            headers={'Idempotency-Key': idem_key, **admin_headers})

    assert add_funds.status_code == 200
    assert SUserDetail.model_validate(add_funds.json())
    assert add_funds.json()['balance'] == amount

    # Тест с таким же idempotency ключом
    add_funds = client.post(f"/users/{user['id']}/add-funds",
                            json={'amount': amount},
                            headers={'Idempotency-Key': idem_key,
                                     **admin_headers})
    assert add_funds.status_code == 409

    user = client.get('/users/me', headers=user_headers).json()
    assert user['balance'] == amount

    old_balance = user['balance']

    # Покупка товара
    purchase = client.post(f"/products/{p1.id}/purchase", headers=user_headers)

    assert purchase.status_code == 200
    assert SInventory.model_validate(purchase.json())

    # Проверка, что деньги списались
    user = client.get('/users/me', headers=user_headers).json()
    assert user['balance'] == old_balance - p1.price

    # Создался инвентарь с купленным товаром
    inventory_repo = InventoryRepository(session)
    inventory = await inventory_repo.find_one_or_fail(and_(Inventory.product_id == p1.id,
                                                           Inventory.user_id == user['id']))
    assert inventory.quantity == 1

    # Создалась транзакция
    transaction_repo = TransactionRepository(session)
    assert await transaction_repo.find_one_or_fail(Transaction.product_id == p1.id,
                                                   Transaction.user_id == user['id'])

    # Использование товара
    use = client.post(f'/products/{p1.id}/use', headers=user_headers)
    assert use.status_code == 200

    # Повторное использование товара (но он закончился)
    use = client.post(f'/products/{p1.id}/use', headers=user_headers)
    assert use.status_code == 400
    await session.rollback()


@pytest.mark.asyncio
async def test_permanent_products_with_purchase(client, session, generate_headers: Callable, products_data):

    user_headers = await generate_headers(Role.USER, session)

    product_repo = ProductRepository(session)
    p1 = await product_repo.create(**products_data[0])  # consumable
    p2 = await product_repo.create(**products_data[1])  # permanent

    product_id = p2.id
    price = p2.price

    await session.commit()

    user = client.get('/users/me', headers=user_headers).json()
    user_repo = UserRepository(session)
    balance = 1000
    await user_repo.update(record_id=user['id'], balance=balance)
    await session.commit()
    old_balance = 1000

    # Покупка товара
    purchase = client.post(f"/products/{product_id}/purchase", headers=user_headers)

    assert purchase.status_code == 200
    assert SInventory.model_validate(purchase.json())

    # Проверка, что деньги списались
    user = client.get('/users/me', headers=user_headers).json()
    assert user['balance'] == old_balance - price

    # Создался инвентарь с купленным товаром
    inventory_repo = InventoryRepository(session)
    inventory = await inventory_repo.find_one_or_fail(and_(Inventory.product_id == product_id,
                                                           Inventory.user_id == user['id']))
    assert inventory.quantity is None

    # Создалась транзакция
    transaction_repo = TransactionRepository(session)
    assert await transaction_repo.find_one_or_fail(Transaction.product_id == product_id,
                                                   Transaction.user_id == user['id'])

    # Повторная покупка товара (но он permanent и уже куплен)
    purchase = client.post(f"/products/{product_id}/purchase", headers=user_headers)
    assert purchase.status_code == 409
    await session.rollback()

    assert user['balance'] == old_balance - price

    # Использование товара (но он permanent)
    use = client.post(f'/products/{product_id}/use', headers=user_headers)
    assert use.status_code == 400
    await session.rollback()
