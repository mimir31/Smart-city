import logging
import math
import random
from datetime import datetime
from typing import Dict, List, Tuple

from src.domain.entities.traffic_fusion import (
    FusedVehicleTelemetry,
    Position,
    RoadSegmentDensity,
    UnifiedTrafficState,
    VehicleClass,
)
from src.infrastructure.external.microservice_clients import microservice_client

logger = logging.getLogger("smart_city_backend.fusion_use_case")


class TrafficFusionUseCase:
    """
    Sensor Fusion Engine combining SUMO simulation vehicle telemetry with YOLO camera detections.
    Updates every second to produce a unified traffic state.
    """

    def __init__(self) -> None:
        self._fallback_step = 0
        self._fallback_vehicles: Dict[str, FusedVehicleTelemetry] = {}

    async def execute_fusion(self) -> UnifiedTrafficState:
        """
        Executes sensor fusion matching and returns the updated UnifiedTrafficState.
        """
        self._fallback_step += 1

        # 1. Fetch raw data asynchronously from microservices
        sumo_vehicles = await microservice_client.fetch_sumo_vehicles()
        yolo_response = await microservice_client.fetch_yolo_detections("CAM_JUNCTION_01")

        fused_vehicles: List[FusedVehicleTelemetry] = []

        if sumo_vehicles:
            # Match SUMO telemetry with YOLO detections
            fused_vehicles = self._fuse_sumo_and_yolo(sumo_vehicles, yolo_response)
        else:
            # Generate dynamic realistic fused state for standalone testing
            fused_vehicles = self._generate_simulated_fused_data()

        # 2. Calculate network-wide congestion metrics & per-road densities
        road_densities, total_speed, emergency_count = self._calculate_road_metrics(fused_vehicles)

        total_count = len(fused_vehicles)
        avg_speed = round(total_speed / total_count, 2) if total_count > 0 else 0.0

        # Calculate network congestion index (0.0 = clear, 100.0 = gridlock)
        # Based on average speed vs free-flow speed (50 km/h) and vehicle density
        speed_factor = max(0.0, (50.0 - avg_speed) / 50.0)
        density_factor = min(1.0, total_count / 80.0)
        congestion_index = round((0.6 * speed_factor + 0.4 * density_factor) * 100.0, 1)

        if congestion_index < 25.0:
            status_str = "SMOOTH"
        elif congestion_index < 55.0:
            status_str = "MODERATE"
        elif congestion_index < 80.0:
            status_str = "CONGESTED"
        else:
            status_str = "GRIDLOCK"

        unified_state = UnifiedTrafficState(
            timestamp=datetime.utcnow(),
            total_vehicles=total_count,
            emergency_vehicles_count=emergency_count,
            average_network_speed_kmh=avg_speed,
            network_congestion_index=congestion_index,
            congestion_status=status_str,
            active_road_segments=len(road_densities),
            road_densities=road_densities,
            vehicles=fused_vehicles,
        )

        return unified_state

    def _fuse_sumo_and_yolo(
        self, sumo_vehicles: List[dict], yolo_response: dict
    ) -> List[FusedVehicleTelemetry]:
        """
        Sensor Fusion Algorithm matching spatial positions and refining vehicle class & confidence.
        """
        yolo_detections = yolo_response.get("detections", [])
        fused_list: List[FusedVehicleTelemetry] = []

        # Map YOLO detections by position proximity
        matched_yolo_ids = set()

        for s_veh in sumo_vehicles:
            s_id = s_veh.get("vehicle_id", "UNKNOWN")
            pos_x = float(s_veh.get("position_x", 0.0))
            pos_y = float(s_veh.get("position_y", 0.0))
            speed_kmh = float(s_veh.get("speed_kmh", 0.0))
            speed_ms = float(s_veh.get("speed_ms", 0.0))
            edge_id = s_veh.get("edge_id", "EDGE_MAIN")
            lane_id = s_veh.get("lane_id", f"{edge_id}_0")
            waiting_time = float(s_veh.get("waiting_time", 0.0))
            s_class_str = s_veh.get("vehicle_class", "passenger").lower()

            # Map SUMO vehicle class to Enum
            v_class = VehicleClass.CAR
            if "bus" in s_class_str:
                v_class = VehicleClass.BUS
            elif "truck" in s_class_str:
                v_class = VehicleClass.TRUCK
            elif "motorcycle" in s_class_str:
                v_class = VehicleClass.MOTORCYCLE
            elif "emergency" in s_class_str:
                v_class = VehicleClass.EMERGENCY_VEHICLE

            is_emergency = v_class == VehicleClass.EMERGENCY_VEHICLE
            yolo_match_id = None
            yolo_confidence = 0.90

            # Perform spatial matching against YOLO bounding boxes
            for y_det in yolo_detections:
                y_id = y_det.get("detection_id")
                if y_id in matched_yolo_ids:
                    continue

                # Estimate distance between spatial pos and bounding box center
                bbox = y_det.get("bounding_box", {})
                b_center_x = (bbox.get("x_min", 0.0) + bbox.get("x_max", 0.0)) / 2.0
                b_center_y = (bbox.get("y_min", 0.0) + bbox.get("y_max", 0.0)) / 2.0

                dist = math.sqrt((pos_x - b_center_x) ** 2 + (pos_y - b_center_y) ** 2)

                # Proximity match threshold
                if dist < 150.0:
                    matched_yolo_ids.add(y_id)
                    yolo_match_id = y_id
                    yolo_confidence = float(y_det.get("confidence", 0.90))

                    # If YOLO vision flags emergency siren beacons, override class
                    if y_det.get("is_emergency", False):
                        is_emergency = True
                        v_class = VehicleClass.EMERGENCY_VEHICLE
                    break

            # Fused confidence score: weighted combination of SUMO (0.95) and YOLO confidence
            fused_confidence = round(min(0.99, max(0.75, 0.5 * yolo_confidence + 0.475)), 4)
            if is_emergency:
                fused_confidence = max(fused_confidence, 0.98)

            fused_list.append(
                FusedVehicleTelemetry(
                    vehicle_id=f"FUSED_{s_id}",
                    sumo_vehicle_id=s_id,
                    yolo_detection_id=yolo_match_id,
                    position=Position(
    x=round(pos_x, 2),
    y=round(pos_y, 2),
    latitude=round(23.0225 + (pos_y / 111000.0), 6),
    longitude=round(
        72.5714
        + (
            pos_x
            / (
                111000.0
                * math.cos(math.radians(23.0225))
            )
        ),
        6,
    ),
),
                    speed_ms=round(speed_ms, 2),
                    speed_kmh=round(speed_kmh, 2),
                    vehicle_class=v_class,
                    road_edge_id=edge_id,
                    lane_id=lane_id,
                    confidence=fused_confidence,
                    is_emergency=is_emergency,
                    waiting_time_seconds=round(waiting_time, 1),
                    last_updated=datetime.utcnow(),
                )
            )

        return fused_list

    def _generate_simulated_fused_data(self) -> List[FusedVehicleTelemetry]:
        """
        Generates continuous realistic fused vehicle metrics for fallback execution.
        """
        if not self._fallback_vehicles:
            classes = [
                (VehicleClass.CAR, False, 0.94),
                (VehicleClass.CAR, False, 0.91),
                (VehicleClass.CAR, False, 0.96),
                (VehicleClass.EV, False, 0.93),
                (VehicleClass.BUS, False, 0.89),
                (VehicleClass.TRUCK, False, 0.92),
                (VehicleClass.MOTORCYCLE, False, 0.87),
                (VehicleClass.EMERGENCY_VEHICLE, True, 0.98),
            ]
            edges = [
    "MAIN_ST_MID",   # Nehru Bridge Corridor
    "EDGE_N01",      # Stadium Road
    "EDGE_E02",      # East Corridor
    "BROADWAY_MID"   # Sardar Patel Stadium Road
            ]
            for i in range(1, 35):
                v_id = f"FUSED_VEH_{i:03d}"
                v_cls, is_emerg, base_conf = random.choice(classes)
                edge = random.choice(edges)
                spd_ms = random.uniform(4.0, 14.0)

                self._fallback_vehicles[v_id] = FusedVehicleTelemetry(
                    vehicle_id=v_id,
                    sumo_vehicle_id=f"SUMO_{i:03d}",
                    yolo_detection_id=f"YOLO_DET_{i:03d}",
                    position=Position(
                        x=round(random.uniform(200.0, 1800.0), 2),
                        y=round(random.uniform(200.0, 1800.0), 2),
                        latitude=round(23.0225 + random.uniform(-0.005, 0.005), 6),
                        longitude=round(72.5714 + random.uniform(-0.005, 0.005), 6),
                    ),
                    speed_ms=round(spd_ms, 2),
                    speed_kmh=round(spd_ms * 3.6, 2),
                    vehicle_class=v_cls,
                    road_edge_id=edge,
                    lane_id=f"{edge}_0",
                    confidence=base_conf,
                    is_emergency=is_emerg,
                    waiting_time_seconds=round(random.uniform(0.0, 12.0), 1),
                    last_updated=datetime.utcnow(),
                )

        # Advance positions & speeds dynamically
        for v in self._fallback_vehicles.values():
            v.position.x += v.speed_ms * 0.8
            if v.position.x > 2000.0:
                v.position.x = 200.0

            if random.random() < 0.1:
                v.speed_ms = 0.0
                v.waiting_time_seconds += 1.0
            else:
                v.speed_ms = max(2.0, min(16.0, v.speed_ms + random.uniform(-0.5, 0.8)))

            v.speed_kmh = round(v.speed_ms * 3.6, 2)
            v.last_updated = datetime.utcnow()

        return list(self._fallback_vehicles.values())

    def _calculate_road_metrics(
        self, vehicles: List[FusedVehicleTelemetry]
    ) -> Tuple[List[RoadSegmentDensity], float, int]:
        """
        Calculates per-road segment density metrics and network totals.
        """
        road_map: Dict[str, List[FusedVehicleTelemetry]] = {}
        total_speed = 0.0
        emergency_count = 0

        for v in vehicles:
            total_speed += v.speed_kmh
            if v.is_emergency:
                emergency_count += 1

            if v.road_edge_id not in road_map:
                road_map[v.road_edge_id] = []
            road_map[v.road_edge_id].append(v)

        road_densities: List[RoadSegmentDensity] = []
        for edge_id, v_list in road_map.items():
            count = len(v_list)
            avg_sp = round(sum(v.speed_kmh for v in v_list) / count, 2) if count > 0 else 0.0
            has_emerg = any(v.is_emergency for v in v_list)

            if count > 12:
                cg_level = "SEVERE"
            elif count > 8:
                cg_level = "HIGH"
            elif count > 4:
                cg_level = "MEDIUM"
            else:
                cg_level = "LOW"

            road_densities.append(
                RoadSegmentDensity(
                    edge_id=edge_id,
                    vehicle_count=count,
                    average_speed_kmh=avg_sp,
                    congestion_level=cg_level,
                    has_emergency_vehicle=has_emerg,
                )
            )

        return road_densities, total_speed, emergency_count


# Global singleton use case instance
traffic_fusion_use_case = TrafficFusionUseCase()
