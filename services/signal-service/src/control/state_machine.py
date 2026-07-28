import logging
from src.domain.schemas import SignalPhaseEnum

logger = logging.getLogger("signal_service.state_machine")


class SignalStateMachine:
    """
    Traffic light phase transition state machine.
    Translates active phase enum into SUMO signal state strings (e.g. 'GGggrrrrGGggrrrr').
    """

    @staticmethod
    def get_phase_pattern(phase: SignalPhaseEnum) -> str:
        """
        Returns SUMO 16-character signal state pattern for given phase enum.
        G = Green, y = Yellow, r = Red
        """
        patterns = {
            SignalPhaseEnum.NORTH_SOUTH_GREEN: "GGggrrrrGGggrrrr",
            SignalPhaseEnum.NORTH_SOUTH_YELLOW: "yyyyrrrryyyyrrrr",
            SignalPhaseEnum.EAST_WEST_GREEN: "rrrrGGggrrrrGGgg",
            SignalPhaseEnum.EAST_WEST_YELLOW: "rrrryyyyrrrryyyy",
            SignalPhaseEnum.EMERGENCY_PRIORITY_OVERRIDE: "GGGGGGGGGGGGGGGG",
            SignalPhaseEnum.ALL_RED_CLEARANCE: "rrrrrrrrrrrrrrrr",
        }
        return patterns.get(phase, "GGggrrrrGGggrrrr")
