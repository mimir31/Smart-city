from fastapi import APIRouter
from src.api.v1.endpoints import (
    emergency,
    explainability,
    health,
    routing,
    signals,
    traffic,
    websocket,
)

api_v1_router = APIRouter()

# Register API v1 modules
api_v1_router.include_router(health.router)
api_v1_router.include_router(traffic.router)
api_v1_router.include_router(routing.router)
api_v1_router.include_router(signals.router)
api_v1_router.include_router(emergency.router)
api_v1_router.include_router(explainability.router)
api_v1_router.include_router(websocket.router)
