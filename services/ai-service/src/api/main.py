import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.router import api_router
from src.config.settings import get_ai_settings
from src.detector.vision_service import vision_service

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s",
)
logger = logging.getLogger("ai_service.main")
settings = get_ai_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Service Lifespan context manager initializing YOLOv8 model weights and vision service.
    """
    logger.info(f"Starting {settings.SERVICE_NAME} v{settings.SERVICE_VERSION}...")
    vision_service.initialize()
    logger.info("AI Vision Service initialized successfully.")
    yield
    logger.info("AI Vision Service shut down.")


app = FastAPI(
    title=settings.SERVICE_NAME,
    version=settings.SERVICE_VERSION,
    description="YOLOv8 Computer Vision Microservice for Real-Time Vehicle Classification & Bounding Box Detection",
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
    Health check endpoint for AI Service.
    """
    return {
        "status": "healthy",
        "service": settings.SERVICE_NAME,
        "yolo_loaded": vision_service.detector.is_yolo_loaded,
        "confidence_threshold": settings.CONFIDENCE_THRESHOLD,
    }
