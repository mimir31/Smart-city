import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware.error_handler import register_exception_handlers
from src.api.v1.router import api_v1_router
from src.config.logging_config import setup_logging
from src.config.settings import get_settings
from src.infrastructure.cache.redis_client import redis_manager
from src.infrastructure.database.session import db_manager
from src.infrastructure.external.microservice_clients import microservice_client
from src.infrastructure.logging.explainability_engine import explainability_engine
from src.infrastructure.workers.fusion_worker import fusion_worker

# 1. Initialize logging
setup_logging()
logger = logging.getLogger("smart_city_backend.main")
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application Lifespan Context Manager.
    Handles startup (DB, Redis, HTTP Clients, Explainability Engine, & Fusion Worker) and shutdown cleanup.
    """
    logger.info("==================================================")
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.PROJECT_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info("==================================================")

    # Startup Infrastructure Connections & Workers
    try:
        db_manager.initialize()
        await redis_manager.initialize()
        await microservice_client.initialize()
        explainability_engine.initialize()
        await fusion_worker.start()
        logger.info("Infrastructure connections, Explainability Engine, and Fusion Worker started successfully.")
    except Exception as err:
        logger.critical(f"Failed to initialize infrastructure connections: {err}", exc_info=True)
        raise

    yield

    # Shutdown Infrastructure Connections
    logger.info("Shutting down Fusion Worker & infrastructure connections...")
    await fusion_worker.stop()
    await microservice_client.close()
    await redis_manager.close()
    await db_manager.close()
    logger.info("Application shutdown complete.")


# 2. Instantiate FastAPI Application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Smart City Traffic Optimization Platform Backend Core API Gateway & Explainability Engine",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# 3. Configure CORS Middleware
if settings.ALLOWED_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# 4. Register Exception Handlers
register_exception_handlers(app)

# 5. Include Versioned API Routers
app.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint returning service status and documentation link.
    """
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "environment": settings.ENVIRONMENT,
        "status": "online",
        "documentation": "/docs",
    }
