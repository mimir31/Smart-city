import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.router import api_router
from src.config.settings import get_simulation_settings
from src.sumo.network_builder import ensure_sumo_configuration_files
from src.traci_client.runner import simulation_runner
from src.traci_client.traci_manager import traci_manager

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s",
)
logger = logging.getLogger("simulation_service.main")
settings = get_simulation_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Service Lifespan context manager initializing TraCI connection & starting background loop.
    """
    logger.info(f"Starting {settings.SERVICE_NAME} v{settings.SERVICE_VERSION}...")
    
    # 1. Ensure SUMO files exist
    ensure_sumo_configuration_files(settings.SUMO_CONFIG_PATH)

    # 2. Initialize TraCI Manager
    await traci_manager.initialize()

    # 3. Automatically start background stepping runner
    await simulation_runner.start()

    yield

    # Teardown
    logger.info("Stopping Simulation Service...")
    await simulation_runner.stop()
    logger.info("Simulation Service stopped.")


app = FastAPI(
    title=settings.SERVICE_NAME,
    version=settings.SERVICE_VERSION,
    description="SUMO + TraCI Traffic Simulation Microservice for Real-Time Telemetry & Vehicle Tracking",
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
    Health check endpoint for Simulation Service.
    """
    state = await traci_manager.get_state()
    return {
        "status": "healthy",
        "service": settings.SERVICE_NAME,
        "engine_mode": state.engine_mode,
        "active_vehicles": state.total_active_vehicles,
    }
