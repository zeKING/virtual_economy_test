from typing import Literal

from fastapi_cache.decorator import cache

from app.shop.dependencies import get_inventory_service
from app.shop.services.inventory_service import InventoryService
from app.users.dependencies import get_current_user, allow_roles, get_user_service
from app.users.models import User, Role
from app.users.schemas import SCurrentUser, SUser, SUserPaginated, SUserInventory, SUserAddFunds, SUserDetail
from fastapi import APIRouter, Depends, Header

from app.users.services.user_service import UserService
from app.users.utils import user_inventory_key_builder


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=SCurrentUser, summary="Get current user")
async def current_user(user: User = Depends(get_current_user)):
    return user


@router.get('', response_model=SUserPaginated, summary="Get list of users",
            description='Role: admin')
@allow_roles(Role.ADMIN)
async def get_users(page: int = 1, limit: int = 10, user: User = Depends(get_current_user),
                    service: UserService = Depends(get_user_service)):

    return await service.get_users(page, limit)


@router.get('/{user_id}', response_model=SUser, summary='Get user data by id')
async def get_user(user_id: int, user: User = Depends(get_current_user),
                   service: UserService = Depends(get_user_service)):
    return await service.get_user(user_id)


@router.get('/{user_id}/detail', response_model=SUserDetail, summary='Get user detailed data by id',
            description='Role: admin')
@allow_roles(Role.ADMIN)
async def get_user_detail(user_id: int, user: User = Depends(get_current_user),
                          service: UserService = Depends(get_user_service)):
    return await service.get_user(user_id)


@router.get('/{user_id}/inventory', response_model=SUserInventory)
@cache(expire=300, namespace='user_inventory', key_builder=user_inventory_key_builder)
async def get_user_inventory(user_id: int, order_by: Literal['name', 'quantity'] = 'name',
                             user: User = Depends(get_current_user),
                             service: InventoryService = Depends(get_inventory_service)):
    return await service.get_user_inventory(user_id, order_by)


@router.post('/{user_id}/add-funds', response_model=SUserDetail, description='Role: admin')
@allow_roles(Role.ADMIN)
async def add_funds_to_user(user_id: int, data: SUserAddFunds,
                            idempotency_key: str = Header(alias='Idempotency-Key'),
                            user: User = Depends(get_current_user),
                            service: UserService = Depends(get_user_service)):
    return await service.add_funds_to_user(user_id, data.model_dump(), idempotency_key, user)
