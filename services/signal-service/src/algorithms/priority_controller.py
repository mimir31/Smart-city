import logging
from typing import List, Tuple, Optional
from src.domain.schemas import ApproachMetrics, SignalPhaseEnum

logger = logging.getLogger("signal_service.priority_controller")


class PriorityController:
    """
    Emergency Vehicle Priority Override & Congestion Reduction Controller.
    Interprets emergency vehicle detection and immediately overrides signal phases.
    """

    @staticmethod
    def check_and_apply_priority(
        approaches: List[ApproachMetrics], force_override: bool = False
    ) -> Tuple[bool, Optional[SignalPhaseEnum], float, float, str]:
        """
        Evaluates emergency vehicle presence.
        Returns:
            (priority_active, forced_phase, green_duration, red_duration, signal_pattern)
        """
        emergency_count = sum(a.emergency_vehicles for a in approaches)

        if emergency_count == 0 and not force_override:
            return False, None, 0.0, 0.0, ""

        logger.info(f"Emergency Priority Override Triggered! (Active vehicles: {emergency_count})")

        # Determine approach corridor with emergency vehicle
        emerg_approach = "NORTH"
        for a in approaches:
            if a.emergency_vehicles > 0:
                emerg_approach = a.approach_id.upper()
                break

        if emerg_approach in ["NORTH", "SOUTH"]:
            priority_phase = SignalPhaseEnum.EMERGENCY_PRIORITY_OVERRIDE
            pattern = "GGGGGGggGGGGGGgg"  # Full North-South Green Priority
            green_sec = 45.0
            red_sec = 5.0
        else:
            priority_phase = SignalPhaseEnum.EMERGENCY_PRIORITY_OVERRIDE
            pattern = "rrrrGGGGrrrrGGGG"  # Full East-West Green Priority
            green_sec = 45.0
            red_sec = 5.0

        return True, priority_phase, green_sec, red_sec, pattern


# Global singleton instance
priority_controller = PriorityController()
