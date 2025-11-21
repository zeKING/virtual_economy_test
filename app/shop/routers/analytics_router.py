from fastapi import APIRouter, Depends
from fastapi_cache.decorator import cache

from app.shop.dependencies import get_analytics_service
from app.shop.schemas.analytics_schemas import SPopularProducts
from app.shop.services.analytics_service import AnalyticsService
from app.users.dependencies import get_current_user
from app.users.models import User
from app.utils import default_key_builder

router = APIRouter(prefix='/analytics', tags=['Аналитика'])


@router.get('/popular-products', response_model=SPopularProducts, dependencies=[Depends(get_current_user)])
@cache(expire=3600, key_builder=default_key_builder)
async def get_popular_products(user: User = Depends(get_current_user),
                               service: AnalyticsService = Depends(get_analytics_service)):
    return await service.get_popular_products()
