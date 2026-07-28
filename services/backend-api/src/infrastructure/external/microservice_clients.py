import logging
from typing import Any, Dict, List, Optional
import httpx

from src.config.settings import get_settings

logger = logging.getLogger("smart_city_backend.microservice_clients")


class MicroserviceClientAdapter:
    """
    HTTP client for retrieving raw telemetry streams from Simulation Service & AI Vision Service.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.client: Optional[httpx.AsyncClient] = None

    async def initialize(self) -> None:
        """
        Initializes the async HTTP client connection pool.
        """
        if not self.client:
            self.client = httpx.AsyncClient(timeout=3.0)

    async def close(self) -> None:
        """
        Closes the HTTP client session.
        """
        if self.client:
            await self.client.aclose()
            self.client = None

    async def fetch_sumo_vehicles(self) -> List[Dict[str, Any]]:
        """
        Fetches live vehicle telemetry from Simulation Service.
        """
        url = f"{self.settings.SIMULATION_SERVICE_URL}/simulation/vehicles"
        try:
            if not self.client:
                await self.initialize()
            response = await self.client.get(url)
            if response.status_code == 200:
                return response.json()
            logger.warning(f"Simulation service returned status {response.status_code}")
            return []
        except Exception as err:
            logger.debug(f"Could not reach Simulation Service at {url}: {err}")
            return []

    async def fetch_yolo_detections(self, camera_id: str = "CAM_JUNCTION_01") -> Dict[str, Any]:
        """
        Fetches live camera detections from AI Vision Service.
        """
        url = f"{self.settings.AI_SERVICE_URL}/vision/detect/camera/{camera_id}"
        try:
            if not self.client:
                await self.initialize()
            response = await self.client.get(url)
            if response.status_code == 200:
                return response.json()
            logger.warning(f"AI service returned status {response.status_code}")
            return {}
        except Exception as err:
            logger.debug(f"Could not reach AI Service at {url}: {err}")
            return {}


    async def fetch_route_recommendation(self, source: str, destination: str, vehicle_class: str = "Car") -> Dict[str, Any]:
        """
        Fetches route recommendation options from Routing Service.
        """
        url = f"{self.settings.ROUTING_SERVICE_URL}/route/recommend"
        payload = {
            "source": source,
            "destination": destination,
            "vehicle_class": vehicle_class,
        }
        try:
            if not self.client:
                await self.initialize()
            response = await self.client.post(url, json=payload)
            if response.status_code == 200:
                return response.json()
            logger.warning(f"Routing service returned status {response.status_code}")
            return {}
        except Exception as err:
            logger.debug(f"Could not reach Routing Service at {url}: {err}")
            return {}


    async def fetch_network_emissions(self) -> Dict[str, Any]:
        """
        Fetches network emission metrics from Routing Service.
        """
        url = f"{self.settings.ROUTING_SERVICE_URL}/emission/network"
        try:
            if not self.client:
                await self.initialize()
            response = await self.client.get(url)
            if response.status_code == 200:
                return response.json()
            logger.warning(f"Routing service returned status {response.status_code}")
            return {}
        except Exception as err:
            logger.debug(f"Could not reach Routing Service at {url}: {err}")
            return {}

    async def fetch_vehicle_emission(self, vehicle_id: str) -> Dict[str, Any]:
        """
        Fetches individual vehicle emission footprint from Routing Service.
        """
        url = f"{self.settings.ROUTING_SERVICE_URL}/emission/vehicle/{vehicle_id}"
        try:
            if not self.client:
                await self.initialize()
            response = await self.client.get(url)
            if response.status_code == 200:
                return response.json()
            logger.warning(f"Routing service returned status {response.status_code}")
            return {}
        except Exception as err:
            logger.debug(f"Could not reach Routing Service at {url}: {err}")
            return {}


    async def fetch_signal_status(self) -> Dict[str, Any]:
        """
        Fetches network traffic signal status from Signal Service.
        """
        url = f"{self.settings.SIGNAL_SERVICE_URL}/signal/status"
        try:
            if not self.client:
                await self.initialize()
            response = await self.client.get(url)
            if response.status_code == 200:
                return response.json()
            logger.warning(f"Signal service returned status {response.status_code}")
            return {}
        except Exception as err:
            logger.debug(f"Could not reach Signal Service at {url}: {err}")
            return {}

    async def update_signal_timing(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sends updated approach telemetry or emergency override to Signal Service.
        """
        url = f"{self.settings.SIGNAL_SERVICE_URL}/signal/update"
        try:
            if not self.client:
                await self.initialize()
            response = await self.client.post(url, json=payload)
            if response.status_code == 200:
                return response.json()
            logger.warning(f"Signal service returned status {response.status_code}")
            return {}
        except Exception as err:
            logger.debug(f"Could not reach Signal Service at {url}: {err}")
            return {}


    async def evaluate_reroute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sends capacity-bounded smart reroute evaluation request to Routing Service.
        """
        url = f"{self.settings.ROUTING_SERVICE_URL}/reroute"
        try:
            if not self.client:
                await self.initialize()
            response = await self.client.post(url, json=payload)
            if response.status_code == 200:
                return response.json()
            logger.warning(f"Routing service returned status {response.status_code}")
            return {}
        except Exception as err:
            logger.debug(f"Could not reach Routing Service at {url}: {err}")
            return {}


# Global singleton client instance
microservice_client = MicroserviceClientAdapter()
