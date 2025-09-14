"""
Streamlit Chat UI Application
Real-time chat interface using WebSocket connection
"""
import streamlit as st
import asyncio
import json
from datetime import datetime
from typing import Dict, Any
import logging
from websocket_client import WebSocketClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="WebSocket Chat",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)


def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "ws_client" not in st.session_state:
        st.session_state.ws_client = None

    if "connected" not in st.session_state:
        st.session_state.connected = False

    if "connection_status" not in st.session_state:
        st.session_state.connection_status = "Disconnected"

    if "error_message" not in st.session_state:
        st.session_state.error_message = None

    if "async_loop" not in st.session_state:
        st.session_state.async_loop = None


def add_message(role: str, content: str, timestamp: str = None):
    """Add a message to the chat history"""
    if timestamp is None:
        timestamp = datetime.now().strftime("%H:%M:%S")

    message = {
        "role": role,
        "content": content,
        "timestamp": timestamp
    }
    st.session_state.messages.append(message)


async def handle_incoming_message(data: Dict[str, Any]):
    """Handle incoming WebSocket messages"""
    content = data.get("content", "")
    timestamp = data.get("timestamp", datetime.now().isoformat())

    formatted_time = datetime.fromisoformat(timestamp).strftime("%H:%M:%S")
    add_message("assistant", content, formatted_time)


async def handle_connection_status(is_connected: bool):
    """Handle connection status changes"""
    st.session_state.connected = is_connected
    st.session_state.connection_status = "Connected" if is_connected else "Disconnected"

    if is_connected:
        add_message("system", "Connected to WebSocket server")
    else:
        add_message("system", "Disconnected from WebSocket server")


async def handle_error(error_msg: str):
    """Handle WebSocket errors"""
    st.session_state.error_message = error_msg
    add_message("system", f"Error: {error_msg}")


async def connect_websocket():
    """Establish WebSocket connection"""
    try:
        if st.session_state.ws_client:
            await st.session_state.ws_client.disconnect()

        client = WebSocketClient("ws://localhost:8081/ghassa")
        client.set_message_callback(handle_incoming_message)
        client.set_connection_callback(handle_connection_status)
        client.set_error_callback(handle_error)

        success = await client.connect()
        if success:
            st.session_state.ws_client = client
            st.session_state.connected = True
            st.session_state.connection_status = "Connected"
            return True
        else:
            st.session_state.connection_status = "Connection Failed"
            return False

    except Exception as e:
        logger.error(f"Connection error: {str(e)}")
        st.session_state.error_message = str(e)
        st.session_state.connection_status = "Connection Error"
        return False


async def disconnect_websocket():
    """Disconnect WebSocket connection"""
    if st.session_state.ws_client:
        await st.session_state.ws_client.disconnect()
        st.session_state.ws_client = None
        st.session_state.connected = False
        st.session_state.connection_status = "Disconnected"


async def send_message(message: str):
    """Send message through WebSocket"""
    if st.session_state.ws_client and st.session_state.connected:
        success = await st.session_state.ws_client.send_message(message)
        if success:
            add_message("user", message)
            return True
    return False


def render_sidebar():
    """Render sidebar with connection controls"""
    with st.sidebar:
        st.title("⚙️ Connection Settings")

        col1, col2 = st.columns(2)
        with col1:
            if st.session_state.connected:
                st.success("🟢 Connected")
            else:
                st.error("🔴 Disconnected")

        with col2:
            st.text(st.session_state.connection_status)

        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔌 Connect", disabled=st.session_state.connected, use_container_width=True):
                asyncio.run(connect_websocket())
                st.rerun()

        with col2:
            if st.button("🔌 Disconnect", disabled=not st.session_state.connected, use_container_width=True):
                asyncio.run(disconnect_websocket())
                st.rerun()

        if st.session_state.error_message:
            st.error(f"Last Error: {st.session_state.error_message}")

        st.divider()

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.error_message = None
            st.rerun()

        st.divider()
        st.caption("WebSocket URL: ws://localhost:8081/ghassa")


def render_chat_interface():
    """Render main chat interface"""
    st.title("💬 WebSocket Chat")

    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                with st.chat_message("user"):
                    st.write(f"**You** ({message['timestamp']})")
                    st.write(message["content"])
            elif message["role"] == "assistant":
                with st.chat_message("assistant"):
                    st.write(f"**Server** ({message['timestamp']})")
                    st.write(message["content"])
            elif message["role"] == "system":
                with st.chat_message("assistant", avatar="⚙️"):
                    st.write(f"**System** ({message['timestamp']})")
                    st.info(message["content"])

    st.divider()

    with st.container():
        col1, col2 = st.columns([5, 1])

        with col1:
            user_input = st.text_input(
                "Type your message...",
                key="user_input",
                placeholder="Enter your message and press Enter",
                disabled=not st.session_state.connected
            )

        with col2:
            send_button = st.button(
                "📤 Send",
                disabled=not st.session_state.connected,
                use_container_width=True
            )

        if (user_input and st.session_state.connected) or send_button:
            if user_input:
                asyncio.run(send_message(user_input))
                st.rerun()


def main():
    """Main application entry point"""
    initialize_session_state()

    render_sidebar()

    render_chat_interface()

    if not st.session_state.connected:
        st.info("👆 Click 'Connect' in the sidebar to start chatting!")


if __name__ == "__main__":
    main()