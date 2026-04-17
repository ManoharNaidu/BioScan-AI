"""BioScan AI Backend Application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import sys

from app.core.config import settings
from app.api import scan_router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    # Configure logging
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.log_level,
    )

    # Create FastAPI app
    app = FastAPI(
        title="BioScan AI API",
        description="Intelligent food ingredient analysis powered by AI",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Configure CORS for frontend
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure per-environment in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routers
    app.include_router(scan_router)

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "version": "1.0.0"}

    # Startup event
    @app.on_event("startup")
    async def startup():
        logger.info("BioScan AI API starting up...")
        logger.info(f"Environment: {'development' if settings.debug else 'production'}")

    # Shutdown event
    @app.on_event("shutdown")
    async def shutdown():
        logger.info("BioScan AI API shutting down...")

    return app


# Create app instance
app = create_app()
