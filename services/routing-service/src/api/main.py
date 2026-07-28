import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.router import api_router
from src.config.settings import get_routing_settings
from src.services.routing_engine import routing_engine

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s",
)
logger = logging.getLogger("routing_service.main")
settings = get_routing_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Service Lifespan context manager initializing road graph topology & algorithms.
    """
    logger.info(f"Starting {settings.SERVICE_NAME} v{settings.SERVICE_VERSION}...")
    routing_engine.initialize()
    logger.info("Eco Routing Engine initialized successfully.")
    yield
    logger.info("Eco Routing Engine shut down.")


app = FastAPI(
    title=settings.SERVICE_NAME,
    version=settings.SERVICE_VERSION,
    description="Eco Route Recommendation Microservice using Dijkstra & A* Graph Algorithms",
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
    Health check endpoint for Routing Service.
    """
    return {
        "status": "healthy",
        "service": settings.SERVICE_NAME,
        "nodes_count": routing_engine.network.graph.number_of_nodes(),
        "edges_count": routing_engine.network.graph.number_of_edges(),
    }
