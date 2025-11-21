import datetime

from sqlalchemy import select, func, text

from app.repository.base import BaseRepository
from app.shop.models import Product, Inventory, Transaction


class ProductRepository(BaseRepository):
    model = Product

    async def get_products_with_count_of_purchase(self):
        # Не уточнили, один и тот же товар для одного пользователя должен 1 или несколько раз считаться.
        query = select(self.model, func.count(Transaction.id)).join(self.model.transactions)
        query = query.group_by(self.model.id)
        query = query.filter(Transaction.created_at > datetime.datetime.utcnow() - datetime.timedelta(days=7))
        query = query.order_by(func.count(Transaction.id).desc())
        query = query.limit(5)
        result = await self.session.execute(query)
        data = result.all()

        mapped_data = []
        for product, count in data:
            mapped_data.append({
                'product': product,
                'purchases_count': count
            })
        return mapped_data


class InventoryRepository(BaseRepository):
    model = Inventory


class TransactionRepository(BaseRepository):
    model = Transaction
