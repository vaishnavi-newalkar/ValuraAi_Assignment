from fastapi import FastAPI
from core.config import get_settings
from core.logging import setup_logging
from api.routes import router


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(settings.debug)

    app = FastAPI(
        title=settings.app_name,
        docs_url="/docs",
        redoc_url=None,
    )
    app.include_router(router, prefix="/api/v1")
    return app


app = create_app()
