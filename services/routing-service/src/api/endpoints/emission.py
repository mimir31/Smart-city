from typing import Optional
from fastapi import APIRouter, Depends, Query, status

from src.domain.schemas import (
    NetworkEmissionResponse,
    VehicleClassEnum,
    VehicleEmissionResponse,
)
from src.services.emission_engine import EmissionEngine, emission_engine

router = APIRouter(prefix="/emission", tags=["Emission Engine"])


def get_emission_engine() -> EmissionEngine:
    return emission_engine


@router.get(
    "/network",
    response_model=NetworkEmissionResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Network-Wide Traffic Emission Analysis",
    description="Returns city-wide network emissions totals including CO2 (kg), fuel consumption (liters), NOx (grams), emission scores, top polluting corridors, and per-road edge metrics.",
)
async def get_network_emissions(
    engine: EmissionEngine = Depends(get_emission_engine),
) -> NetworkEmissionResponse:
    """
    Returns city-wide network traffic emission totals and road corridor breakdown.
    """
    return engine.calculate_network_emissions()


@router.get(
    "/vehicle/{vehicle_id}",
    response_model=VehicleEmissionResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Individual Vehicle Emission Footprint",
    description="Calculates CO2, fuel consumption, NOx, and emission score for a specific vehicle based on class, speed, distance, and traffic density.",
)
async def get_vehicle_emission(
    vehicle_id: str,
    vehicle_class: Optional[VehicleClassEnum] = Query(default=VehicleClassEnum.CAR, description="Vehicle class"),
    speed_kmh: float = Query(default=45.0, description="Average speed in km/h"),
    distance_km: float = Query(default=5.0, description="Distance traveled in km"),
    density: int = Query(default=6, description="Traffic density / vehicle count"),
    engine: EmissionEngine = Depends(get_emission_engine),
) -> VehicleEmissionResponse:
    """
    Returns emission footprint for an individual vehicle.
    """
    return engine.calculate_vehicle_emission(
        vehicle_id=vehicle_id,
        vehicle_class=vehicle_class,
        speed_kmh=speed_kmh,
        distance_km=distance_km,
        density=density,
    )
