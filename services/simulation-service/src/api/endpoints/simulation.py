from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status

from src.api.dependencies import get_traci_manager
from src.domain.schemas import (
    IntersectionTelemetry,
    SimulationState,
    VehicleTelemetry,
)
from src.traci_client.runner import simulation_runner
from src.traci_client.traci_manager import TraCIManager

router = APIRouter(prefix="/simulation", tags=["Traffic Simulation"])


@router.get(
    "/state",
    response_model=SimulationState,
    status_code=status.HTTP_200_OK,
    summary="Get Global Traffic Simulation State",
    description="Returns current simulation status, total active vehicles, average network speed, waiting time, and total queue length.",
)
async def get_simulation_state(
    manager: TraCIManager = Depends(get_traci_manager),
) -> SimulationState:
    """
    Returns global summary state of the traffic simulation.
    """
    return await manager.get_state()


@router.get(
    "/vehicles",
    response_model=List[VehicleTelemetry],
    status_code=status.HTTP_200_OK,
    summary="Get Active Vehicles Telemetry List",
    description="Continuously receives and returns real-time telemetry for all vehicles on the network including position, speed, lane, edge ID, class, and waiting time.",
)
async def get_vehicles(
    edge_id: Optional[str] = Query(default=None, description="Filter vehicles by road edge ID"),
    vehicle_class: Optional[str] = Query(default=None, description="Filter vehicles by class (passenger, bus, truck, motorcycle, emergency)"),
    manager: TraCIManager = Depends(get_traci_manager),
) -> List[VehicleTelemetry]:
    """
    Returns active vehicle telemetry list.
    """
    return await manager.get_vehicles(edge_id=edge_id, vehicle_class=vehicle_class)


@router.get(
    "/intersections",
    response_model=List[IntersectionTelemetry],
    status_code=status.HTTP_200_OK,
    summary="Get Network Intersections & Traffic Light Telemetry",
    description="Returns all road network intersections with current traffic light signal states, total halted vehicle queue lengths, and incoming lane queue metrics.",
)
async def get_intersections(
    manager: TraCIManager = Depends(get_traci_manager),
) -> List[IntersectionTelemetry]:
    """
    Returns intersection telemetry list.
    """
    return await manager.get_intersections()


@router.post(
    "/start",
    status_code=status.HTTP_200_OK,
    summary="Start Simulation Stepping Loop",
)
async def start_simulation():
    """
    Starts the background asynchronous simulation stepping task.
    """
    await simulation_runner.start()
    return {"message": "Simulation stepping loop started successfully."}


@router.post(
    "/stop",
    status_code=status.HTTP_200_OK,
    summary="Stop Simulation Stepping Loop",
)
async def stop_simulation():
    """
    Stops the background simulation stepping loop.
    """
    await simulation_runner.stop()
    return {"message": "Simulation stepping loop stopped."}
