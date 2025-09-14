"""
WebSocket Client Module
Handles connection and communication with the WebSocket server
"""
import asyncio
import json
import logging
from typing import Optional, Callable, Any
from datetime import datetime
import websockets
from websockets.client import WebSocketClientProtocol
from websockets.exceptions import ConnectionClosedError, WebSocketException

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebSocketClient:
    """WebSocket client for handling real-time communication"""

    def __init__(self, url: str = "ws://localhost:8081/ghassa"):
        self.url = url
        self.websocket: Optional[WebSocketClientProtocol] = None
        self.is_connected = False
        self.message_callback: Optional[Callable] = None
        self.connection_callback: Optional[Callable] = None
        self.error_callback: Optional[Callable] = None
        self._running = False
        self._receive_task: Optional[asyncio.Task] = None

    async def connect(self) -> bool:
        """Establish WebSocket connection"""
        try:
            logger.info(f"Attempting to connect to {self.url}")
            self.websocket = await websockets.connect(
                self.url,
                ping_interval=20,
                ping_timeout=10,
                close_timeout=10
            )
            self.is_connected = True
            self._running = True
            logger.info("WebSocket connection established")

            if self.connection_callback:
                await self.connection_callback(True)

            self._receive_task = asyncio.create_task(self._receive_messages())
            return True

        except Exception as e:
            logger.error(f"Failed to connect: {str(e)}")
            self.is_connected = False
            if self.error_callback:
                await self.error_callback(f"Connection failed: {str(e)}")
            return False

    async def disconnect(self):
        """Close WebSocket connection"""
        self._running = False

        if self._receive_task:
            self._receive_task.cancel()
            try:
                await self._receive_task
            except asyncio.CancelledError:
                pass

        if self.websocket:
            try:
                await self.websocket.close()
                logger.info("WebSocket connection closed")
            except Exception as e:
                logger.error(f"Error closing connection: {str(e)}")
            finally:
                self.websocket = None
                self.is_connected = False

        if self.connection_callback:
            await self.connection_callback(False)

    async def send_message(self, message: str) -> bool:
        """Send message through WebSocket"""
        if not self.is_connected or not self.websocket:
            logger.error("Cannot send message: Not connected")
            if self.error_callback:
                await self.error_callback("Not connected to server")
            return False

        try:
            message_data = {
                "content": message,
                "timestamp": datetime.now().isoformat(),
                "type": "user_message"
            }

            await self.websocket.send(json.dumps(message_data))
            logger.info(f"Message sent: {message}")
            return True

        except ConnectionClosedError:
            logger.error("Connection lost while sending message")
            self.is_connected = False
            if self.error_callback:
                await self.error_callback("Connection lost")
            await self.reconnect()
            return False

        except Exception as e:
            logger.error(f"Failed to send message: {str(e)}")
            if self.error_callback:
                await self.error_callback(f"Failed to send: {str(e)}")
            return False

    async def _receive_messages(self):
        """Continuously receive messages from WebSocket"""
        while self._running and self.websocket:
            try:
                message = await self.websocket.recv()
                logger.info(f"Message received: {message}")

                try:
                    data = json.loads(message)
                except json.JSONDecodeError:
                    data = {"content": message, "type": "server_message"}

                if self.message_callback:
                    await self.message_callback(data)

            except ConnectionClosedError:
                logger.warning("Connection closed by server")
                self.is_connected = False
                if self.connection_callback:
                    await self.connection_callback(False)
                if self._running:
                    await self.reconnect()
                break

            except asyncio.CancelledError:
                logger.info("Receive task cancelled")
                break

            except Exception as e:
                logger.error(f"Error receiving message: {str(e)}")
                if self.error_callback:
                    await self.error_callback(f"Receive error: {str(e)}")

    async def reconnect(self, max_retries: int = 3, delay: int = 2):
        """Attempt to reconnect to WebSocket server"""
        for attempt in range(max_retries):
            logger.info(f"Reconnection attempt {attempt + 1}/{max_retries}")
            await asyncio.sleep(delay)

            if await self.connect():
                logger.info("Reconnection successful")
                return True

        logger.error("Max reconnection attempts reached")
        if self.error_callback:
            await self.error_callback("Failed to reconnect after multiple attempts")
        return False

    def set_message_callback(self, callback: Callable):
        """Set callback for incoming messages"""
        self.message_callback = callback

    def set_connection_callback(self, callback: Callable):
        """Set callback for connection status changes"""
        self.connection_callback = callback

    def set_error_callback(self, callback: Callable):
        """Set callback for errors"""
        self.error_callback = callback


async def create_client(
    url: str = "ws://localhost:8081/ghassa",
    message_callback: Optional[Callable] = None,
    connection_callback: Optional[Callable] = None,
    error_callback: Optional[Callable] = None
) -> WebSocketClient:
    """Factory function to create and connect WebSocket client"""
    client = WebSocketClient(url)

    if message_callback:
        client.set_message_callback(message_callback)
    if connection_callback:
        client.set_connection_callback(connection_callback)
    if error_callback:
        client.set_error_callback(error_callback)

    await client.connect()
    return client