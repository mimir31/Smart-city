import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from src.infrastructure.messaging.websocket_manager import ws_manager

logger = logging.getLogger("smart_city_backend.ws_endpoint")

router = APIRouter(tags=["Real-Time WebSockets Stream"])


@router.websocket("/ws")
async def websocket_telemetry_endpoint(websocket: WebSocket) -> None:
    """
    WebSocket endpoint streaming real-time vehicle updates, signal phase updates,
    emergency alerts, and congestion metrics every 1 second.
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive & receive client pings/messages
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text('{"type":"pong"}')
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)
    except Exception as err:
        logger.debug(f"WebSocket client loop terminated: {err}")
        await ws_manager.disconnect(websocket)
