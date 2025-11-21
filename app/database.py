from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.config import settings

print(settings.DB_URL)
engine = create_async_engine(settings.DB_URL, pool_size=5, max_overflow=10, pool_pre_ping=True, pool_recycle=3600)

async_session = async_sessionmaker(bind=engine, expire_on_commit=False)


# для server_default
def get_sql_now():
    return text("UTC_TIMESTAMP()")
