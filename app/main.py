"""FastAPI application factory and lifespan management."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.logging import get_logger, setup_logging
from database.connection import DatabaseManager

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize resources on startup and clean up on shutdown."""
    settings: Settings = app.state.settings
    db_manager: DatabaseManager = app.state.db_manager

    setup_logging(settings)
    logger.info("starting_application", app_name=settings.app_name, env=settings.app_env)

    await db_manager.create_tables()
    logger.info("database_ready")

    yield

    await db_manager.dispose()
    logger.info("application_shutdown")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = settings or get_settings()
    db_manager = DatabaseManager(settings)

    app = FastAPI(
        title=settings.app_name,
        description="Production-ready AI chatbot with RAG, tools, and streaming",
        version="1.0.0",
        lifespan=lifespan,
        debug=settings.debug,
    )

    app.state.settings = settings
    app.state.db_manager = db_manager

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    from api.routes import chat, documents, health

    app.include_router(health.router, tags=["health"])
    app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
    app.include_router(documents.router, prefix="/api/v1", tags=["documents"])

    return app
