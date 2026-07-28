from fastapi import APIRouter
from src.api.endpoints import vision

api_router = APIRouter()
api_router.include_router(vision.router)
