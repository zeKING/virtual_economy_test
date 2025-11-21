from app.shop.models import ProductType
from app.shop.repositories import ProductRepository


class ProductSeeder:

    @staticmethod
    async def run(session):
        products = [
            {
                "name": "Буст на день",
                "description": "Описание",
                "type": ProductType.CONSUMABLE,
                "price": 100
            },
            {
                "name": "Премиум-статус",
                "description": "Описание",
                "type": ProductType.PERMANENT,
                "price": 500
            }
        ]

        product_repo = ProductRepository(session)
        await product_repo.bulk_create(products)
