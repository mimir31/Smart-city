import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional

from src.algorithms.priority_controller import priority_controller
from src.algorithms.webster_model import webster_optimizer
from src.control.state_machine import SignalStateMachine
from src.domain.schemas import (
    ApproachMetrics,
    IntersectionSignalStatus,
    SignalNetworkStatusResponse,
    SignalPhaseEnum,
    SignalUpdateRequest,
)

logger = logging.getLogger("signal_service.engine")


class AdaptiveSignalEngine:
    """
    Main Adaptive Signal Control Engine orchestrating traffic light state machines,
    Webster timing optimizations, and emergency vehicle priority overrides.
    """

    def __init__(self) -> None:
        self.intersections: Dict[str, IntersectionSignalStatus] = {}
        self.approach_data: Dict[str, List[ApproachMetrics]] = {}

    def initialize(self) -> None:
        """
        Initializes 4 key network intersections with default adaptive signal parameters.
        """
        initial_junctions = [
    ("INT_01", "Nehru Bridge"),
    ("INT_02", "Iskcon Cross Road"),
    ("INT_03", "Shivranjani Cross Road"),
    ("INT_04", "SG Highway"),
    ("INT_05", "Kalupur Railway Station"),
    ("INT_06", "Sardar Patel Stadium"),
]

        for inter_id, name in initial_junctions:
            # Seed 4 approaches per junction
            approaches = [
                ApproachMetrics(approach_id="NORTH", queue_length=4, average_waiting_time=14.0, emergency_vehicles=0, traffic_density=12),
                ApproachMetrics(approach_id="SOUTH", queue_length=3, average_waiting_time=11.0, emergency_vehicles=0, traffic_density=10),
                ApproachMetrics(approach_id="EAST", queue_length=2, average_waiting_time=8.0, emergency_vehicles=0, traffic_density=6),
                ApproachMetrics(approach_id="WEST", queue_length=5, average_waiting_time=18.0, emergency_vehicles=0, traffic_density=14),
            ]
            self.approach_data[inter_id] = approaches

            green_dur, red_dur, cycle_len, reduction_pct = webster_optimizer.optimize_signal_timing(approaches)

            self.intersections[inter_id] = IntersectionSignalStatus(
                intersection_id=inter_id,
                intersection_name=name,
                current_phase=SignalPhaseEnum.NORTH_SOUTH_GREEN,
                signal_state_pattern=SignalStateMachine.get_phase_pattern(SignalPhaseEnum.NORTH_SOUTH_GREEN),
                green_duration_seconds=green_dur,
                red_duration_seconds=red_dur,
                yellow_duration_seconds=4.0,
                cycle_length_seconds=cycle_len,
                priority_override_active=False,
                total_intersection_queue=14,
                average_intersection_delay_seconds=12.8,
                congestion_reduction_percent=reduction_pct,
                last_updated=datetime.utcnow(),
            )

        logger.info(f"Adaptive Signal Engine initialized across {len(self.intersections)} network intersections.")

    def get_network_status(self) -> SignalNetworkStatusResponse:
        """
        Returns status payload for GET /signal/status
        """
        if not self.intersections:
            self.initialize()

        status_list = list(self.intersections.values())
        active_overrides = sum(1 for s in status_list if s.priority_override_active)

        return SignalNetworkStatusResponse(
            intersections_count=len(status_list),
            adaptive_mode_enabled=True,
            active_priority_overrides=active_overrides,
            intersections=status_list,
        )

    def update_intersection_signal(
        self, request: SignalUpdateRequest
    ) -> IntersectionSignalStatus:
        """
        Updates signal timing and phase dynamically for POST /signal/update
        """
        inter_id = request.intersection_id.upper()
        if inter_id not in self.intersections:
            inter_name = f"Junction {inter_id}"
        else:
            inter_name = self.intersections[inter_id].intersection_name

        self.approach_data[inter_id] = request.approaches

        # 1. Check for Emergency Priority Override
        is_priority, prio_phase, prio_green, prio_red, prio_pattern = priority_controller.check_and_apply_priority(
            request.approaches, force_override=request.force_emergency_override
        )

        total_queue = sum(a.queue_length for a in request.approaches)
        avg_delay = (
            sum(a.average_waiting_time for a in request.approaches) / len(request.approaches)
            if request.approaches
            else 0.0
        )

        if is_priority and prio_phase:
            # Priority mode override
            status = IntersectionSignalStatus(
                intersection_id=inter_id,
                intersection_name=inter_name,
                current_phase=prio_phase,
                signal_state_pattern=prio_pattern,
                green_duration_seconds=prio_green,
                red_duration_seconds=prio_red,
                yellow_duration_seconds=4.0,
                cycle_length_seconds=prio_green + prio_red + 4.0,
                priority_override_active=True,
                total_intersection_queue=total_queue,
                average_intersection_delay_seconds=round(avg_delay, 1),
                congestion_reduction_percent=38.5,
                last_updated=datetime.utcnow(),
            )
        else:
            # Standard Adaptive Webster Optimization
            green_dur, red_dur, cycle_len, reduction_pct = webster_optimizer.optimize_signal_timing(request.approaches)

            # Determine dominant queue direction to select active phase
            ns_q = sum(a.queue_length for a in request.approaches if a.approach_id.upper() in ["NORTH", "SOUTH"])
            ew_q = sum(a.queue_length for a in request.approaches if a.approach_id.upper() in ["EAST", "WEST"])

            phase = SignalPhaseEnum.NORTH_SOUTH_GREEN if ns_q >= ew_q else SignalPhaseEnum.EAST_WEST_GREEN
            pattern = SignalStateMachine.get_phase_pattern(phase)

            status = IntersectionSignalStatus(
                intersection_id=inter_id,
                intersection_name=inter_name,
                current_phase=phase,
                signal_state_pattern=pattern,
                green_duration_seconds=green_dur,
                red_duration_seconds=red_dur,
                yellow_duration_seconds=4.0,
                cycle_length_seconds=cycle_len,
                priority_override_active=False,
                total_intersection_queue=total_queue,
                average_intersection_delay_seconds=round(avg_delay, 1),
                congestion_reduction_percent=reduction_pct,
                last_updated=datetime.utcnow(),
            )

        self.intersections[inter_id] = status
        return status


# Global singleton signal engine instance
signal_engine = AdaptiveSignalEngine()
