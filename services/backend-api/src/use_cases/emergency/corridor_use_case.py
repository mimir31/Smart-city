import logging
import math
import uuid
from datetime import datetime, timedelta
from typing import List, Optional

from src.domain.entities.emergency_corridor import (
    EmergencyActiveResponse,
    EmergencyCorridor,
    EmergencyEndRequest,
    EmergencyStartRequest,
    EmergencyStatusEnum,
    GreenWaveJunction,
)
from src.infrastructure.cache.emergency_cache import emergency_cache
from src.infrastructure.external.microservice_clients import microservice_client

logger = logging.getLogger("smart_city_backend.emergency_corridor_use_case")


class EmergencyCorridorUseCase:
    """
    Emergency Corridor Engine responsible for:
    1. Finding fastest emergency route via Routing Engine
    2. Synchronizing traffic signals & creating rolling green waves
    3. Predicting arrival times (ETAs) per junction
    4. Restoring normal adaptive signal timing after emergency vehicle passes
    """

    async def start_corridor(self, request: EmergencyStartRequest) -> EmergencyCorridor:
        """
        Triggers emergency green wave corridor for an approaching vehicle.
        """
        logger.info(f"Starting Emergency Corridor for vehicle '{request.vehicle_id}' ({request.source} -> {request.destination})")

        # 1. Query Routing Service for Fastest Route
        route_data = await microservice_client.fetch_route_recommendation(
            source=request.source,
            destination=request.destination,
            vehicle_class="Emergency Vehicle",
        )

        # Parse fastest route node sequence
        fastest_path = ["INT_01", "INT_03", "INT_04"]
        total_dist_km = 1.8
        total_eta_sec = 99.7

        if route_data and "routes" in route_data:
            for r in route_data["routes"]:
                if r.get("route_type") == "Fastest":
                    fastest_path = r.get("path_nodes", fastest_path)
                    total_dist_km = r.get("total_distance_km", total_dist_km)
                    total_eta_sec = r.get("total_travel_time_seconds", total_eta_sec)
                    break

        # Calculate arrival times (ETAs) per junction along green wave
        corridor_id = f"CORRIDOR_{int(datetime.utcnow().timestamp())}_{uuid.uuid4().hex[:4].upper()}"
        now = datetime.utcnow()
        avg_speed_kmh = max(30.0, request.average_speed_kmh)

        green_wave_junctions: List[GreenWaveJunction] = []
        cumulative_dist_km = 0.0

        for idx, node_id in enumerate(fastest_path):
            if idx > 0:
                cumulative_dist_km += total_dist_km / max(1, len(fastest_path) - 1)

            # Travel time to node in seconds
            node_eta_sec = (cumulative_dist_km / avg_speed_kmh) * 3600.0
            node_eta_time = now + timedelta(seconds=node_eta_sec)

            # Pre-emptively lock signal green for approaching junctions
            is_locked = idx < 3

            green_wave_junctions.append(
                GreenWaveJunction(
                    intersection_id=node_id,
                    name=f"Junction {node_id}",
                    sequence_order=idx + 1,
                    distance_from_vehicle_km=round(cumulative_dist_km, 2),
                    predicted_arrival_seconds=round(node_eta_sec, 1),
                    predicted_arrival_time=node_eta_time,
                    signal_locked_green=is_locked,
                    status="LOCKED_GREEN" if is_locked else "APPROACHING",
                )
            )

        corridor = EmergencyCorridor(
            corridor_id=corridor_id,
            vehicle_id=request.vehicle_id,
            vehicle_type=request.vehicle_type,
            source_node=request.source,
            destination_node=request.destination,
            status=EmergencyStatusEnum.ACTIVE,
            fastest_path_nodes=fastest_path,
            total_distance_km=round(total_dist_km, 2),
            total_eta_seconds=round(total_eta_sec, 1),
            total_eta_minutes=round(total_eta_sec / 60.0, 1),
            current_vehicle_speed_kmh=avg_speed_kmh,
            green_wave_junctions=green_wave_junctions,
            start_time=now,
        )

        # 2. Synchronize Traffic Signals: Lock green wave open via Signal Service
        await self._apply_signal_locks(fastest_path, lock_active=True)

        # 3. Store corridor state
        await emergency_cache.add_corridor(corridor)
        return corridor

    async def end_corridor(self, request: EmergencyEndRequest) -> List[EmergencyCorridor]:
        """
        Halts emergency corridor and restores normal Webster adaptive signal timing.
        """
        deactivated: List[EmergencyCorridor] = []

        if request.corridor_id:
            c = await emergency_cache.deactivate_corridor(request.corridor_id)
            if c:
                deactivated.append(c)

        if request.vehicle_id:
            c_list = await emergency_cache.deactivate_by_vehicle(request.vehicle_id)
            deactivated.extend(c_list)

        # Restore normal adaptive signal timing across released junctions
        for c in deactivated:
            await self._apply_signal_locks(c.fastest_path_nodes, lock_active=False)

        return deactivated

    async def get_active_corridors(self) -> EmergencyActiveResponse:
        """
        Returns all active emergency green wave corridors.
        """
        active_list = await emergency_cache.get_active_corridors()
        return EmergencyActiveResponse(
            active_corridors_count=len(active_list),
            corridors=active_list,
        )

    async def _apply_signal_locks(self, junction_ids: List[str], lock_active: bool) -> None:
        """
        Sends signal synchronization update commands to Signal Service.
        """
        for j_id in junction_ids:
            try:
                payload = {
                    "intersection_id": j_id,
                    "force_emergency_override": lock_active,
                    "approaches": [
                        {
                            "approach_id": "NORTH",
                            "queue_length": 0,
                            "average_waiting_time": 0.0,
                            "emergency_vehicles": 1 if lock_active else 0,
                            "traffic_density": 5,
                        }
                    ],
                }
                await microservice_client.update_signal_timing(payload)
            except Exception as err:
                logger.warning(f"Could not apply signal lock to junction '{j_id}': {err}")


# Global singleton use case instance
emergency_corridor_use_case = EmergencyCorridorUseCase()
