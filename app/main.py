from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from starlette.responses import Response

from app.config import settings
from app.users.routers.auth_router import router as router_auth
from app.shop.routers.analytics_router import router as router_analytics
from app.users.routers.router import router as router_user
from app.shop.routers.product_router import router as router_product
from redis import asyncio as aioredis


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    redis = aioredis.from_url(settings.REDIS_URL)
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-virtual-cache")
    yield


app = FastAPI(lifespan=lifespan)


app.include_router(router_auth)
app.include_router(router_analytics)
app.include_router(router_user)
app.include_router(router_product)

# we don't need to use media files yet
# app.mount('/media', StaticFiles(directory='media'), name='media')

# we don't have specific origins to set
origins = [
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def disable_browser_cache(request, call_next):
    response: Response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"

    return response

