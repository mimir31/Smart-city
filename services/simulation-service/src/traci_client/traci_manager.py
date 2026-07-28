import asyncio
import logging
import math
import random
import time
from typing import Dict, List, Optional

from src.config.settings import get_simulation_settings
from src.domain.schemas import (
    IntersectionTelemetry,
    LaneQueueMetrics,
    SimulationState,
    VehicleClassEnum,
    VehicleTelemetry,
)

logger = logging.getLogger("simulation_service.traci_manager")

try:
    import traci
    import sumolib
    TRACI_AVAILABLE = True
except ImportError:
    TRACI_AVAILABLE = False
    logger.warning("SUMO TraCI python library not installed. Defaulting to Simulated Telemetry Engine.")


class TraCIManager:
    """
    Manages connection to SUMO via TraCI, stepping execution, and real-time telemetry extraction.
    Provides dual-mode capability:
    1. TraCI native SUMO mode (when SUMO binaries & sockets are active)
    2. Dynamic Realistic Telemetry Engine (when running without SUMO binaries)
    """

    def __init__(self) -> None:
        self.settings = get_simulation_settings()
        self.is_running: bool = False
        self.current_step: int = 0
        self.simulated_time_seconds: float = 0.0
        self.engine_mode: str = "Uninitialized"

        # Telemetry Cache
        self._vehicles: Dict[str, VehicleTelemetry] = {}
        self._intersections: Dict[str, IntersectionTelemetry] = {}
        self._traci_connected: bool = False
        self._lock = asyncio.Lock()

    async def initialize(self) -> None:
        """
        Initializes the simulation connection or fallback engine.
        """
        async with self._lock:
            if TRACI_AVAILABLE:
                try:
                    # Attempt TraCI connection if SUMO process is running
                    if traci.isLoaded():
                        self.engine_mode = "TraCI_SUMO"
                        self._traci_connected = True
                        logger.info("Successfully connected to active SUMO instance via TraCI.")
                        return
                except Exception as err:
                    logger.debug(f"TraCI direct attachment pending: {err}")

            # Initialize Telemetry Engine
            self.engine_mode = "Simulated_Telemetry_Engine"
            self._init_simulated_network()
            logger.info("Initialized Dynamic Realistic Telemetry Engine.")

    def _init_simulated_network(self) -> None:
        """
        Initializes a 4-junction urban grid topology with vehicles for fallback mode.
        """
        self._intersections = {
            "INT_01": IntersectionTelemetry(
    intersection_id="INT_01",
    name="Nehru Bridge",
                signal_state="GGggrrrrGGggrrrr",
                total_queue_length=3,
                average_waiting_time=12.5,
                incoming_lanes=[
                    LaneQueueMetrics(lane_id="EDGE_N01_0", queue_length_vehicles=2, queue_length_meters=14.0, average_speed_ms=2.1, halting_vehicles_count=2),
                    LaneQueueMetrics(lane_id="EDGE_W01_0", queue_length_vehicles=1, queue_length_meters=7.0, average_speed_ms=4.5, halting_vehicles_count=1),
                ],
            ),
            
              "INT_02": IntersectionTelemetry(
    intersection_id="INT_02",
    name="Iskcon Cross Road",
                signal_state="rrrrGGggrrrrGGgg",
                total_queue_length=5,
                average_waiting_time=18.2,
                incoming_lanes=[
                    LaneQueueMetrics(lane_id="EDGE_E02_0", queue_length_vehicles=3, queue_length_meters=21.0, average_speed_ms=1.2, halting_vehicles_count=3),
                    LaneQueueMetrics(lane_id="EDGE_S02_0", queue_length_vehicles=2, queue_length_meters=14.0, average_speed_ms=0.5, halting_vehicles_count=2),
                ],
            ),
            
                "INT_03": IntersectionTelemetry(
    intersection_id="INT_03",
    name="Shivranjani Cross Road",
                signal_state="GGggrrrrGGggrrrr",
                total_queue_length=1,
                average_waiting_time=4.1,
                incoming_lanes=[
                    LaneQueueMetrics(lane_id="EDGE_N03_0", queue_length_vehicles=1, queue_length_meters=7.0, average_speed_ms=8.2, halting_vehicles_count=1),
                ],
            ),
            
                "INT_04": IntersectionTelemetry(
    intersection_id="INT_04",
    name="SG Highway",
                signal_state="yyyyrrrryyyyrrrr",
                total_queue_length=4,
                average_waiting_time=15.0,
                incoming_lanes=[
                    LaneQueueMetrics(lane_id="EDGE_W04_0", queue_length_vehicles=4, queue_length_meters=28.0, average_speed_ms=0.0, halting_vehicles_count=4),
                ],
            ),
        }

        # Seed 40 initial simulated vehicles across edges
        classes = [
            VehicleClassEnum.PASSENGER,
            VehicleClassEnum.PASSENGER,
            VehicleClassEnum.PASSENGER,
            VehicleClassEnum.BUS,
            VehicleClassEnum.TRUCK,
            VehicleClassEnum.EMERGENCY,
        ]

        edges = ["EDGE_N01", "EDGE_W01", "EDGE_E02", "EDGE_S02", "EDGE_N03", "EDGE_W04", "MAIN_ST_MID", "BROADWAY_MID"]

        self._vehicles = {}
        for i in range(1, 45):
            v_id = f"VEH_{i:03d}"
            edge = random.choice(edges)
            v_class = random.choice(classes)
            speed_ms = random.uniform(5.0, 14.0) if v_class != VehicleClassEnum.BUS else random.uniform(4.0, 10.0)

            self._vehicles[v_id] = VehicleTelemetry(
                vehicle_id=v_id,
                position_x=random.uniform(100.0, 1500.0),
                position_y=random.uniform(100.0, 1500.0),
                speed_ms=speed_ms,
                speed_kmh=round(speed_ms * 3.6, 2),
                lane_id=f"{edge}_0",
                edge_id=edge,
                vehicle_class=v_class,
                waiting_time=random.uniform(0.0, 15.0),
                distance_traveled=random.uniform(50.0, 2000.0),
                angle=random.choice([0.0, 90.0, 180.0, 270.0]),
            )

    async def step_simulation(self) -> None:
        """
        Executes one step of simulation, collecting updated vehicle & intersection telemetry.
        """
        async with self._lock:
            self.current_step += 1
            self.simulated_time_seconds += self.settings.STEP_LENGTH

            if self._traci_connected and TRACI_AVAILABLE:
                try:
                    await asyncio.to_thread(traci.simulationStep)
                    self._extract_traci_telemetry()
                    return
                except Exception as err:
                    logger.error(f"TraCI simulation step error: {err}. Switching to Fallback Engine.")
                    self._traci_connected = False
                    self.engine_mode = "Simulated_Telemetry_Engine"

            # Execute Simulated Fallback Telemetry Step
            self._step_simulated_engine()

    def _extract_traci_telemetry(self) -> None:
        """
        Extracts telemetry from native SUMO via TraCI API calls.
        """
        if not TRACI_AVAILABLE:
            return

        try:
            # 1. Vehicles
            vehicle_ids = traci.vehicle.getIDList()
            updated_vehicles = {}
            for v_id in vehicle_ids:
                pos = traci.vehicle.getPosition(v_id)
                speed_ms = traci.vehicle.getSpeed(v_id)
                lane_id = traci.vehicle.getLaneID(v_id)
                edge_id = traci.vehicle.getRoadID(v_id)
                v_class_str = traci.vehicle.getVehicleClass(v_id)
                waiting_time = traci.vehicle.getWaitingTime(v_id)
                distance = traci.vehicle.getDistance(v_id)
                angle = traci.vehicle.getAngle(v_id)

                # Map vehicle class
                v_class = VehicleClassEnum.PASSENGER
                if "bus" in v_class_str.lower():
                    v_class = VehicleClassEnum.BUS
                elif "truck" in v_class_str.lower():
                    v_class = VehicleClassEnum.TRUCK
                elif "motorcycle" in v_class_str.lower():
                    v_class = VehicleClassEnum.MOTORCYCLE
                elif "emergency" in v_class_str.lower() or "ambulance" in v_class_str.lower():
                    v_class = VehicleClassEnum.EMERGENCY

                updated_vehicles[v_id] = VehicleTelemetry(
                    vehicle_id=v_id,
                    position_x=round(pos[0], 2),
                    position_y=round(pos[1], 2),
                    speed_ms=round(speed_ms, 2),
                    speed_kmh=round(speed_ms * 3.6, 2),
                    lane_id=lane_id,
                    edge_id=edge_id,
                    vehicle_class=v_class,
                    waiting_time=round(waiting_time, 2),
                    distance_traveled=round(distance, 2),
                    angle=round(angle, 2),
                )
            self._vehicles = updated_vehicles

            # 2. Intersections / Traffic Lights
            tls_ids = traci.trafficlight.getIDList()
            updated_intersections = {}
            for tls_id in tls_ids:
                state = traci.trafficlight.getRedYellowGreenState(tls_id)
                lanes = traci.trafficlight.getControlledLanes(tls_id)

                lane_metrics = []
                total_queue = 0
                for l_id in set(lanes):
                    halting = traci.lane.getLastStepHaltingNumber(l_id)
                    avg_speed = traci.lane.getLastStepMeanSpeed(l_id)
                    lane_metrics.append(
                        LaneQueueMetrics(
                            lane_id=l_id,
                            queue_length_vehicles=halting,
                            queue_length_meters=round(halting * 7.5, 1),
                            average_speed_ms=round(avg_speed, 2),
                            halting_vehicles_count=halting,
                        )
                    )
                    total_queue += halting

                updated_intersections[tls_id] = IntersectionTelemetry(
                    intersection_id=tls_id,
                    name=f"Junction {tls_id}",
                    signal_state=state,
                    total_queue_length=total_queue,
                    average_waiting_time=round(total_queue * 4.2, 1),
                    incoming_lanes=lane_metrics,
                )
            self._intersections = updated_intersections

        except Exception as err:
            logger.error(f"Error extracting TraCI telemetry: {err}")

    def _step_simulated_engine(self) -> None:
        """
        Updates positions, speeds, waiting times, and traffic signal states in fallback engine mode.
        """
        # 1. Update Vehicles
        for v_id, v in list(self._vehicles.items()):
            # Move vehicle position forward based on heading angle
            angle_rad = math.radians(v.angle)
            v.position_x += v.speed_ms * math.cos(angle_rad)
            v.position_y += v.speed_ms * math.sin(angle_rad)
            v.distance_traveled += v.speed_ms

            # Wrap coordinates around grid bounds
            if v.position_x > 2000.0:
                v.position_x = 100.0
            if v.position_y > 2000.0:
                v.position_y = 100.0

            # Simulate speed fluctuations and traffic signal stops
            if random.random() < 0.15:
                v.speed_ms = 0.0
                v.waiting_time += self.settings.STEP_LENGTH
            else:
                v.speed_ms = max(2.0, min(16.0, v.speed_ms + random.uniform(-1.0, 1.5)))
                v.waiting_time = max(0.0, v.waiting_time - 0.5)

            v.speed_kmh = round(v.speed_ms * 3.6, 2)
            v.position_x = round(v.position_x, 2)
            v.position_y = round(v.position_y, 2)

        # 2. Cycle Intersection Signals periodically
        if self.current_step % 15 == 0:
            for inter in self._intersections.values():
                if inter.signal_state.startswith("GG"):
                    inter.signal_state = "yyyyrrrryyyyrrrr"
                elif inter.signal_state.startswith("yy"):
                    inter.signal_state = "rrrrGGggrrrrGGgg"
                else:
                    inter.signal_state = "GGggrrrrGGggrrrr"

                # Recalculate queue length metrics
                inter.total_queue_length = sum(
                    v.waiting_time > 2.0 for v in self._vehicles.values() if v.edge_id in inter.name
                ) + random.randint(0, 3)

    async def get_state(self) -> SimulationState:
        """
        Returns global simulation summary state.
        """
        async with self._lock:
            total_active = len(self._vehicles)
            avg_speed = (
                sum(v.speed_kmh for v in self._vehicles.values()) / total_active
                if total_active > 0
                else 0.0
            )
            total_wait = sum(v.waiting_time for v in self._vehicles.values())
            total_queue = sum(inter.total_queue_length for inter in self._intersections.values())

            return SimulationState(
                is_running=self.is_running,
                current_step=self.current_step,
                simulated_time_seconds=round(self.simulated_time_seconds, 1),
                total_active_vehicles=total_active,
                average_speed_kmh=round(avg_speed, 2),
                total_waiting_time_seconds=round(total_wait, 1),
                total_network_queue_length=total_queue,
                engine_mode=self.engine_mode,
            )

    async def get_vehicles(self, edge_id: Optional[str] = None, vehicle_class: Optional[str] = None) -> List[VehicleTelemetry]:
        """
        Returns list of active vehicle telemetry data, with optional filtering.
        """
        async with self._lock:
            vehicles = list(self._vehicles.values())
            if edge_id:
                vehicles = [v for v in vehicles if v.edge_id == edge_id]
            if vehicle_class:
                vehicles = [v for v in vehicles if v.vehicle_class.value == vehicle_class.lower()]
            return vehicles

    async def get_intersections(self) -> List[IntersectionTelemetry]:
        """
        Returns list of all network intersection telemetry states.
        """
        async with self._lock:
            return list(self._intersections.values())


# Global singleton manager instance
traci_manager = TraCIManager()
