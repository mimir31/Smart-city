import asyncio
import logging
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

from src.domain.entities.explainability import (
    DecisionCategoryEnum,
    DecisionLogItem,
    ExplainabilityLogsResponse,
)

logger = logging.getLogger("smart_city_backend.explainability_engine")


class ExplainabilityEngine:
    """
    Central Explainability Engine recording human-readable decision explanations across
    signal controls, eco routing, capacity rerouting, emergency corridors, and sensor fusion.
    """

    def __init__(self, max_buffer_size: int = 200) -> None:
        self.max_buffer_size = max_buffer_size
        self._logs: List[DecisionLogItem] = []
        self._lock = asyncio.Lock()

    def initialize(self) -> None:
        """
        Initializes the explainability engine with pre-seeded human-readable operational decision logs.
        """
        if self._logs:
            return

        now = datetime.utcnow()

        sample_logs = [
            DecisionLogItem(
                log_id=f"LOG_{uuid.uuid4().hex[:6].upper()}",
                timestamp=now - timedelta(seconds=12),
                category=DecisionCategoryEnum.SIGNAL_CONTROL,
                chosen_action="EXTEND_GREEN_PHASE",
                reason="Green extended because waiting time exceeded threshold.",
                input_data={
                    "intersection_id": "INT_01",
                    "approach": "NORTH_SOUTH",
                    "queue_length": 14,
                    "average_waiting_time_seconds": 18.2,
                    "waiting_threshold_seconds": 15.0,
                },
                expected_benefit="Reduces queue delay by 24.5% and prevents bottleneck spillback onto Nehru Bridge Corridor.",
                confidence=0.95,
            ),
            DecisionLogItem(
                log_id=f"LOG_{uuid.uuid4().hex[:6].upper()}",
                timestamp=now - timedelta(seconds=28),
                category=DecisionCategoryEnum.EMERGENCY_CORRIDOR,
                chosen_action="PRIORITY_GREEN_OVERRIDE",
                reason="Emergency priority green override triggered for Ambulance AMBULANCE_911 on North approach.",
                input_data={
                    "vehicle_id": "AMBULANCE_911",
                    "vehicle_type": "Ambulance",
                    "approaching_junction": "INT_01",
                    "distance_km": 0.35,
                    "emergency_siren_active": True,
                },
                expected_benefit="Clears junction queue 49.8 seconds ahead of ambulance, granting uninterrupted green wave.",
                confidence=0.98,
            ),
            DecisionLogItem(
                log_id=f"LOG_{uuid.uuid4().hex[:6].upper()}",
                timestamp=now - timedelta(seconds=45),
                category=DecisionCategoryEnum.SMART_REROUTING,
                chosen_action="CAPACITY_BOUNDED_DIVERSION",
                reason="Smart Reroute approved 9 vehicles (30.0% max ratio) to Western Bypass. 21 excess vehicles rejected to prevent secondary gridlock on Eastern Corridor.",
                input_data={
                    "congested_road": "ROAD_05_04",
                    "current_density": 14,
                    "road_capacity": 28,
                    "vehicles_requesting_reroute": 30,
                    "max_diversion_limit_pct": 30.0,
                    "bypass_utilization_pct": 30.8,
                },
                expected_benefit="Diverts traffic to available capacity while protecting Western Bypass utilization below 85.0% threshold.",
                confidence=0.92,
            ),
            DecisionLogItem(
                log_id=f"LOG_{uuid.uuid4().hex[:6].upper()}",
                timestamp=now - timedelta(seconds=62),
                category=DecisionCategoryEnum.ECO_ROUTING,
                chosen_action="SELECT_ECO_ROUTE",
                reason="Eco Route selected for Electric Vehicle (EV) via Western Bypass, reducing tailpipe CO2 emissions by 100% and saving 0.12L fuel.",
                input_data={
                    "source": "INT_01",
                    "destination": "INT_04",
                    "vehicle_class": "EV",
                    "fastest_time_sec": 112.9,
                    "eco_time_sec": 144.0,
                    "co2_savings_grams": 296.84,
                },
                expected_benefit="Achieves 98.5 green eco score while adding under 30 seconds to total travel time.",
                confidence=0.96,
            ),
            DecisionLogItem(
                log_id=f"LOG_{uuid.uuid4().hex[:6].upper()}",
                timestamp=now - timedelta(seconds=80),
                category=DecisionCategoryEnum.SENSOR_FUSION,
                chosen_action="OVERRIDE_CLASSIFICATION",
                reason="Fused SUMO vehicle SUMO_008 with YOLO vision detection DET_008 (Confidence: 0.98), overriding classification to Emergency Vehicle due to detected flashing siren beacons.",
                input_data={
                    "sumo_vehicle_id": "SUMO_008",
                    "yolo_detection_id": "DET_008",
                    "spatial_distance_m": 12.4,
                    "beacon_red_ratio": 0.16,
                    "beacon_blue_ratio": 0.09,
                },
                expected_benefit="Instantly alerts Signal Engine to prepare emergency green wave prior to physical junction arrival.",
                confidence=0.98,
            ),
        ]

        self._logs.extend(sample_logs)
        logger.info(f"Explainability Engine initialized with {len(self._logs)} decision logs.")

    async def log_decision(
        self,
        category: DecisionCategoryEnum,
        chosen_action: str,
        reason: str,
        input_data: Dict[str, Any],
        expected_benefit: str,
        confidence: float = 0.95,
    ) -> DecisionLogItem:
        """
        Logs a new decision entry into the ring buffer.
        """
        async with self._lock:
            item = DecisionLogItem(
                log_id=f"LOG_{uuid.uuid4().hex[:6].upper()}",
                timestamp=datetime.utcnow(),
                category=category,
                chosen_action=chosen_action,
                reason=reason,
                input_data=input_data,
                expected_benefit=expected_benefit,
                confidence=confidence,
            )
            self._logs.insert(0, item)
            # Enforce max buffer size
            if len(self._logs) > self.max_buffer_size:
                self._logs.pop()
            return item

    async def get_explainability_logs(
        self, category_filter: Optional[str] = None, limit: int = 50
    ) -> ExplainabilityLogsResponse:
        """
        Retrieves human-readable decision logs, with optional category filtering.
        """
        self.initialize()

        async with self._lock:
            filtered = self._logs
            if category_filter:
                cat_upper = category_filter.upper()
                filtered = [
                    l for l in filtered if l.category.value.upper() == cat_upper or cat_upper in l.category.value.upper()
                ]

            result_logs = filtered[:limit]

            return ExplainabilityLogsResponse(
                total_logs_count=len(result_logs),
                category_filter=category_filter,
                logs=result_logs,
            )


# Global singleton explainability engine instance
explainability_engine = ExplainabilityEngine()
