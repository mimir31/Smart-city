from fastapi import APIRouter
from src.api.endpoints import simulation

api_router = APIRouter()
api_router.include_router(simulation.router)
