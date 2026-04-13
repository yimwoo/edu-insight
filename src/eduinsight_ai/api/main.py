from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from eduinsight_ai.api.routes.crawl_jobs import router as crawl_jobs_router
from eduinsight_ai.api.routes.generate import router as generate_router
from eduinsight_ai.api.routes.health import router as health_router
from eduinsight_ai.api.routes.search import router as search_router
from eduinsight_ai.api.routes.sources import router as sources_router
from eduinsight_ai.config.logging import configure_logging
from eduinsight_ai.config.settings import ensure_artifact_root, get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()
    
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        ensure_artifact_root(settings)
        yield

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Pipeline-first MVP scaffold for EduInsight-AI",
        lifespan=lifespan,
    )

    app.include_router(health_router)
    app.include_router(sources_router)
    app.include_router(crawl_jobs_router)
    app.include_router(search_router)
    app.include_router(generate_router)
    return app


app = create_app()
