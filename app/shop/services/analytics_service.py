from app.shop.repositories import ProductRepository


class AnalyticsService:
    def __init__(self, session):
        self.session = session

    async def get_popular_products(self):
        product_repo = ProductRepository(self.session)

        popular_products = await product_repo.get_products_with_count_of_purchase()

        return {'products': popular_products}
