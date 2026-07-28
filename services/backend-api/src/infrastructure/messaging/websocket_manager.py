import asyncio
import json
import logging
from typing import List, Set
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger("smart_city_backend.websocket_manager")


class WebSocketConnectionManager:
    """
    High-performance WebSocket connection manager broadcasting real-time traffic telemetry,
    signal phase updates, emergency corridor alerts, and congestion metrics to connected clients.
    """

    def __init__(self) -> None:
        self.active_connections: Set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        """
        Accepts and registers a new client WebSocket connection.
        """
        await websocket.accept()
        async with self._lock:
            self.active_connections.add(websocket)
        logger.info(f"WebSocket client connected. Total connections: {len(self.active_connections)}")

    async def disconnect(self, websocket: WebSocket) -> None:
        """
        Unregisters a disconnected WebSocket client.
        """
        async with self._lock:
            self.active_connections.discard(websocket)
        logger.info(f"WebSocket client disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast_json(self, message: dict) -> None:
        """
        Broadcasts a JSON payload to all active WebSocket clients.
        Fails gracefully for stale/disconnected sockets.
        """
        async with self._lock:
            if not self.active_connections:
                return
            stale_connections: List[WebSocket] = []
            payload_str = json.dumps(message, default=str)

            for connection in list(self.active_connections):
                try:
                    await connection.send_text(payload_str)
                except Exception as err:
                    logger.debug(f"Failed to send to WebSocket client, marking stale: {err}")
                    stale_connections.append(connection)

            for stale in stale_connections:
                self.active_connections.discard(stale)


# Global singleton instance
ws_manager = WebSocketConnectionManager()
