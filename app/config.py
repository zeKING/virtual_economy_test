from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DEBUG: bool
    DB_URL: str
    KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_DAYS: int
    SUPERUSER_USERNAME: str | None
    SUPERUSER_EMAIL: str | None
    SUPERUSER_PASSWORD: str | None
    REDIS_URL: str
    CELERY_BROKER_URL: str
    CELERY_BACKEND_URL: str
    model_config = SettingsConfigDict(env_file=".env")


settings: Settings = Settings()
