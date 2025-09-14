"""
Test WebSocket Server
A simple WebSocket server for testing the chat application
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
import logging
from datetime import datetime
from typing import List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="WebSocket Test Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ConnectionManager:
    """Manage WebSocket connections"""

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)


manager = ConnectionManager()


@app.get("/")
async def root():
    return {"message": "WebSocket Test Server Running", "endpoint": "/ghassa"}


@app.websocket("/ghassa")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for chat communication"""
    await manager.connect(websocket)

    try:
        welcome_message = {
            "content": "Welcome to the WebSocket chat server!",
            "timestamp": datetime.now().isoformat(),
            "type": "server_message"
        }
        await websocket.send_text(json.dumps(welcome_message))

        while True:
            data = await websocket.receive_text()
            logger.info(f"Received: {data}")

            try:
                message_data = json.loads(data)
                content = message_data.get("content", "")

                response = {
                    "content": f"Echo: {content}",
                    "timestamp": datetime.now().isoformat(),
                    "type": "server_message"
                }

                await websocket.send_text(json.dumps(response))

                if content.lower() == "ping":
                    pong_response = {
                        "content": "Pong! 🏓",
                        "timestamp": datetime.now().isoformat(),
                        "type": "server_message"
                    }
                    await websocket.send_text(json.dumps(pong_response))

            except json.JSONDecodeError:
                error_response = {
                    "content": f"Received: {data}",
                    "timestamp": datetime.now().isoformat(),
                    "type": "server_message"
                }
                await websocket.send_text(json.dumps(error_response))

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8081, log_level="info")