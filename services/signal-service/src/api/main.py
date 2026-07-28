import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.router import api_router
from src.config.settings import get_signal_settings
from src.services.signal_engine import signal_engine

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s",
)
logger = logging.getLogger("signal_service.main")
settings = get_signal_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Service Lifespan context manager initializing Adaptive Signal Engine.
    """
    logger.info(f"Starting {settings.SERVICE_NAME} v{settings.SERVICE_VERSION}...")
    signal_engine.initialize()
    logger.info("Adaptive Signal Control Engine initialized successfully.")
    yield
    logger.info("Adaptive Signal Control Engine shut down.")


app = FastAPI(
    title=settings.SERVICE_NAME,
    version=settings.SERVICE_VERSION,
    description="Adaptive Traffic Light Timing & Emergency Vehicle Priority Override Microservice",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for Signal Service.
    """
    status_resp = signal_engine.get_network_status()
    return {
        "status": "healthy",
        "service": settings.SERVICE_NAME,
        "intersections_count": status_resp.intersections_count,
        "active_priority_overrides": status_resp.active_priority_overrides,
    }
