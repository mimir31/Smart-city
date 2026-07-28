import asyncio
import logging
from datetime import datetime

from src.infrastructure.cache.emergency_cache import emergency_cache
from src.infrastructure.cache.fusion_cache import fusion_cache
from src.infrastructure.external.microservice_clients import microservice_client
from src.infrastructure.messaging.websocket_manager import ws_manager
from src.use_cases.traffic.fusion_use_case import traffic_fusion_use_case

logger = logging.getLogger("smart_city_backend.fusion_worker")


class FusionEngineWorker:
    """
    Background worker loop that executes sensor fusion matching every 1 second
    and streams real-time vehicle updates, signal updates, emergency alerts,
    and congestion metrics via WebSockets.
    """

    def __init__(self) -> None:
        self._task: asyncio.Task | None = None
        self._stop_event = asyncio.Event()

    async def start(self) -> None:
        """
        Starts the 1-second fusion background task.
        """
        if self._task and not self._task.done():
            logger.warning("Fusion Engine Worker is already running.")
            return

        self._stop_event.clear()
        logger.info("Starting Fusion Engine Background Worker (Interval: 1.0s)...")
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        """
        Stops the fusion background task gracefully.
        """
        logger.info("Stopping Fusion Engine Background Worker...")
        self._stop_event.set()
        if self._task:
            await asyncio.gather(self._task, return_exceptions=True)
            self._task = None
        logger.info("Fusion Engine Background Worker stopped.")

    async def _run_loop(self) -> None:
        """
        Internal loop executing sensor fusion and broadcasting WebSockets payload every 1 second.
        """
        while not self._stop_event.is_set():
            start_time = asyncio.get_running_loop().time()
            try:
                # 1. Execute Sensor Fusion Use Case
                unified_state = await traffic_fusion_use_case.execute_fusion()

                # 2. Save unified traffic state to cache & publish to Redis
                await fusion_cache.update_state(unified_state)

                # 3. Fetch auxiliary signal and emergency states for unified WebSocket stream
                signals_data = await microservice_client.fetch_signal_status()
                active_emergencies = await emergency_cache.get_active_corridors()

                # 4. Construct unified WebSocket streaming frame
                ws_payload = {
                    "type": "REALTIME_TRAFFIC_TELEMETRY",
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": {
                        "vehicle_updates": [v.model_dump(mode="json") for v in unified_state.vehicles],
                        "signal_updates": signals_data.get("intersections", []),
                        "emergency_alerts": [e.model_dump(mode="json") for e in active_emergencies],
                        "congestion_updates": {
                            "network_congestion_index": unified_state.network_congestion_index,
                            "congestion_status": unified_state.congestion_status,
                            "average_network_speed_kmh": unified_state.average_network_speed_kmh,
                            "active_road_segments": unified_state.active_road_segments,
                            "road_densities": [r.model_dump(mode="json") for r in unified_state.road_densities],
                        },
                    },
                }

                # 5. Broadcast to all active WebSocket connections
                await ws_manager.broadcast_json(ws_payload)

            except Exception as err:
                logger.error(f"Error in Fusion Engine background loop: {err}", exc_info=True)

            elapsed = asyncio.get_running_loop().time() - start_time
            sleep_time = max(0.01, 1.0 - elapsed)
            try:
                await asyncio.sleep(sleep_time)
            except asyncio.CancelledError:
                break


# Global singleton worker instance
fusion_worker = FusionEngineWorker()
