from typing import Any, Dict
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field

from src.api.v1.schemas.common import ResponseWrapper
from src.infrastructure.external.microservice_clients import microservice_client

router = APIRouter(prefix="", tags=["Eco Routing & Smart Rerouting Gateway"])


class RouteGatewayRequest(BaseModel):
    source: str = Field(default="INT_01", description="Origin intersection ID")
    destination: str = Field(default="INT_04", description="Destination intersection ID")
    vehicle_class: str = Field(default="Car", description="Vehicle class (Car, Truck, Bus, Motorcycle, EV, Emergency Vehicle)")


@router.post(
    "/route/recommend",
    response_model=ResponseWrapper[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    summary="Gateway Eco Route Recommendations",
    description="Proxies route requests to the Routing Service, returning ranked Fastest, Eco, and Balanced routes.",
)
async def gateway_recommend_routes(request: RouteGatewayRequest) -> ResponseWrapper[Dict[str, Any]]:
    """
    Gateway route recommendation endpoint.
    """
    res = await microservice_client.fetch_route_recommendation(
        source=request.source,
        destination=request.destination,
        vehicle_class=request.vehicle_class,
    )
    return ResponseWrapper(
        success=True,
        message="Eco route recommendations calculated successfully.",
        data=res,
    )


@router.post(
    "/reroute",
    response_model=ResponseWrapper[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    summary="Gateway Smart Capacity-Bounded Rerouting",
    description="Proxies rerouting requests to evaluate road capacity, future density predictions, and maximum diversion limits to prevent secondary gridlock.",
)
async def gateway_evaluate_reroute(payload: Dict[str, Any]) -> ResponseWrapper[Dict[str, Any]]:
    """
    Gateway reroute evaluation endpoint.
    """
    res = await microservice_client.evaluate_reroute(payload)
    return ResponseWrapper(
        success=True,
        message="Capacity-bounded reroute evaluation completed successfully.",
        data=res,
    )


@router.get(
    "/emission/network",
    response_model=ResponseWrapper[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    summary="Gateway Network-Wide Traffic Emission Footprint",
    description="Returns city-wide network emissions totals (CO2 kg, fuel liters, NOx grams, top polluting corridors) from the Emission Engine.",
)
async def gateway_network_emissions() -> ResponseWrapper[Dict[str, Any]]:
    """
    Gateway network emissions endpoint.
    """
    res = await microservice_client.fetch_network_emissions()
    return ResponseWrapper(
        success=True,
        message="Network emissions retrieved successfully.",
        data=res,
    )


@router.get(
    "/emission/vehicle/{vehicle_id}",
    response_model=ResponseWrapper[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    summary="Gateway Individual Vehicle Emission Footprint",
    description="Returns individual vehicle emission metrics (CO2 grams, fuel liters, NOx grams, emission score) from the Emission Engine.",
)
async def gateway_vehicle_emission(vehicle_id: str) -> ResponseWrapper[Dict[str, Any]]:
    """
    Gateway vehicle emission endpoint.
    """
    res = await microservice_client.fetch_vehicle_emission(vehicle_id)
    return ResponseWrapper(
        success=True,
        message=f"Vehicle emission profile for '{vehicle_id}' retrieved successfully.",
        data=res,
    )
