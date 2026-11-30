"""WebSocket endpoint for streaming hand landmarks."""
import asyncio
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from backend.models.schemas import FrameData

logger = logging.getLogger(__name__)
router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, data: FrameData):
        for connection in self.active_connections:
            try:
                await connection.send_text(data.model_dump_json())
            except Exception:
                pass

manager = ConnectionManager()

@router.websocket("/ws/events")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)