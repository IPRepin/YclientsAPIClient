from functools import lru_cache

from annotated_types import Timezone
from pydantic.v1 import BaseSettings
from pydantic_settings import SettingsConfigDict

from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_ignore_empty=True, extra="ignore"
    )

    YCLIENTS_PARTNER_TOKEN: str
    YCLIENTS_USER_TOKEN: str
    YCLIENTS_COMPANY_ID: int
    FORM_ID: int

    WEBHOOK_URL: str

    DATABASE_URL: str

    TIMEZONE: str = "Europe/Moscow"

    FASTAPI_API_V1_PATH: str = "/api/v1"
    FASTAPI_TITLE: str = "YClients API client"
    FASTAPI_DESCRIPTION: str = "YClients API для интеграции с сервисом YClients"
    FASTAPI_DOCS_URL: str | None = f"{FASTAPI_API_V1_PATH}/docs"
    FASTAPI_OPENAPI_URL: str | None = f"{FASTAPI_API_V1_PATH}/openapi.json"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings: Settings = get_settings()
