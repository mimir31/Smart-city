from fastapi import APIRouter
from src.api.endpoints import signal

api_router = APIRouter()
api_router.include_router(signal.router)
