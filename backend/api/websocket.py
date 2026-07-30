import json
import asyncio
from fastapi import WebSocket, WebSocketDisconnect

manager_instance = None


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                self.disconnect(connection)

    async def send_heartbeat(self, websocket: WebSocket):
        try:
            await websocket.send_text(json.dumps({"type": "heartbeat"}))
        except Exception:
            pass


def get_manager():
    global manager_instance
    if manager_instance is None:
        manager_instance = ConnectionManager()
    return manager_instance


async def websocket_endpoint(websocket: WebSocket):
    manager = get_manager()
    await manager.connect(websocket)
    try:
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=60)
                if data == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                await manager.send_heartbeat(websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)