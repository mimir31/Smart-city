import asyncio
import logging
from typing import Dict, List, Optional
from src.domain.entities.emergency_corridor import EmergencyCorridor, EmergencyStatusEnum

logger = logging.getLogger("smart_city_backend.emergency_cache")


class EmergencyCacheStore:
    """
    Thread-safe in-memory store for active emergency corridors and signal locks.
    """

    def __init__(self) -> None:
        self._active_corridors: Dict[str, EmergencyCorridor] = {}
        self._lock = asyncio.Lock()

    async def add_corridor(self, corridor: EmergencyCorridor) -> None:
        """
        Adds or updates an active emergency corridor.
        """
        async with self._lock:
            self._active_corridors[corridor.corridor_id] = corridor
            logger.info(f"Registered active emergency corridor '{corridor.corridor_id}' for vehicle '{corridor.vehicle_id}'")

    async def deactivate_corridor(self, corridor_id: str) -> Optional[EmergencyCorridor]:
        """
        Halts and removes an emergency corridor.
        """
        async with self._lock:
            if corridor_id in self._active_corridors:
                corridor = self._active_corridors.pop(corridor_id)
                corridor.status = EmergencyStatusEnum.COMPLETED
                logger.info(f"Deactivated emergency corridor '{corridor_id}'")
                return corridor
            return None

    async def deactivate_by_vehicle(self, vehicle_id: str) -> List[EmergencyCorridor]:
        """
        Halts corridors associated with a vehicle ID.
        """
        async with self._lock:
            deactivated = []
            keys_to_remove = [cid for cid, c in self._active_corridors.items() if c.vehicle_id == vehicle_id]
            for cid in keys_to_remove:
                c = self._active_corridors.pop(cid)
                c.status = EmergencyStatusEnum.COMPLETED
                deactivated.append(c)
            return deactivated

    async def get_active_corridors(self) -> List[EmergencyCorridor]:
        """
        Returns list of all active emergency corridors.
        """
        async with self._lock:
            return list(self._active_corridors.values())


# Global singleton instance
emergency_cache = EmergencyCacheStore()
