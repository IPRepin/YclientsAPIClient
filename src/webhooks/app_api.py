from fastapi import FastAPI
from uvicorn import lifespan

from src.config.config import settings
from src.webhooks.yclients_webhook import webhook_router


def register_app() -> FastAPI:
    # FastAPI

    app = FastAPI(
        title=settings.FASTAPI_TITLE,
        description=settings.FASTAPI_DESCRIPTION,
        docs_url=settings.FASTAPI_DOCS_URL,
        openapi_url=settings.FASTAPI_OPENAPI_URL,
    )

    register_router(app)
    return app


def register_router(app: FastAPI) -> None:
    # API
    app.include_router(
        webhook_router,
        tags=["Вебхук уведомлений"],
    )
