from fastapi import APIRouter
from src.api.endpoints import emission, reroute, route

api_router = APIRouter()
api_router.include_router(route.router)
api_router.include_router(emission.router)
api_router.include_router(reroute.router)
