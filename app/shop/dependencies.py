from fastapi import Depends

from app.dependencies import get_session
from app.shop.services.analytics_service import AnalyticsService
from app.shop.services.inventory_service import InventoryService
from app.shop.services.product_service import ProductService


async def get_product_service(session=Depends(get_session)):
    return ProductService(session)


async def get_inventory_service(session=Depends(get_session)):
    return InventoryService(session)


async def get_analytics_service(session=Depends(get_session)):
    return AnalyticsService(session)
