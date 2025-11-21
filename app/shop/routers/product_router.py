from fastapi import APIRouter, Depends

from app.shop.dependencies import get_product_service
from app.shop.schemas.inventory_schemas import SInventory
from app.shop.schemas.product_schemas import SProductPaginated
from app.shop.services.product_service import ProductService
from app.users.dependencies import allow_roles, get_current_user
from app.users.models import Role, User

router = APIRouter(prefix="/products", tags=["Товары"])


@router.get('', response_model=SProductPaginated, description='Получение товаров')
async def get_products(page: int = 1, limit: int = 10, user: User = Depends(get_current_user),
                       service: ProductService = Depends(get_product_service)):
    return await service.get_products(page, limit)


@router.post('/{product_id}/purchase', response_model=SInventory, description='Покупка товара пользователем')
@allow_roles(Role.USER)
async def purchase_product(product_id: int, user: User = Depends(get_current_user),
                           service: ProductService = Depends(get_product_service)):
    return await service.purchase_product(product_id, user)


@router.post('/{product_id}/use', response_model=SInventory, description='Использование товара')
@allow_roles(Role.USER)
async def use_product(product_id: int, user: User = Depends(get_current_user),
                      service: ProductService = Depends(get_product_service)):
    return await service.use_product(product_id, user)
