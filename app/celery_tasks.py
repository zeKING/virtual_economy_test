import asyncio
import datetime

from fastapi_cache import FastAPICache
from sqlalchemy import and_

from app.celery_app import celery
from app.config import settings
from app.users.models import User
from redis import asyncio as aioredis


async def clear_user_inventory_cache():
    redis = aioredis.from_url(settings.REDIS_URL)
    async for key in redis.scan_iter("fastapi-virtual-cache:user_inventory:*"):
        await redis.delete(key)


@celery.task
def clear_user_inventory_cache_task():
    asyncio.run(clear_user_inventory_cache())
