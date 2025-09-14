# WebSocket Chat Application

A real-time chat application using Streamlit UI and WebSocket communication.

## Features

- Real-time bidirectional communication
- Clean and intuitive Streamlit chat interface
- Automatic reconnection on connection loss
- Error handling and status indicators
- Message timestamps
- Connection status monitoring

## Project Structure

```
websocket_chat/
├── streamlit_app.py      # Main Streamlit chat UI application
├── websocket_client.py   # WebSocket client implementation
├── test_server.py        # Test WebSocket server (for demonstration)
├── requirements.txt      # Python dependencies
├── run.sh               # Script to run both server and client
└── README.md            # This file
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Option 1: Using the provided test server

1. Start the test WebSocket server:
```bash
python test_server.py
```

2. In a new terminal, start the Streamlit app:
```bash
streamlit run streamlit_app.py
```

### Option 2: Using the run script

```bash
chmod +x run.sh
./run.sh
```

### Option 3: Connect to your existing server

If you already have a WebSocket server running at `ws://localhost:8081/ghassa`, just run:
```bash
streamlit run streamlit_app.py
```

## How to Use

1. Click the "Connect" button in the sidebar to establish WebSocket connection
2. Type your message in the input field
3. Press Enter or click "Send" to send the message
4. View incoming messages in the chat interface
5. Use "Disconnect" to close the connection
6. Use "Clear Chat" to clear the message history

## Architecture

- **WebSocket Client**: Handles connection, reconnection, and message queuing
- **Streamlit UI**: Provides interactive chat interface with real-time updates
- **Test Server**: Echo server that responds to messages (for testing)

## WebSocket Message Format

Messages are exchanged in JSON format:
```json
{
    "content": "message text",
    "timestamp": "ISO 8601 timestamp",
    "type": "user_message/server_message"
}
```

## Features Implemented

- ✅ Industry-standard code structure
- ✅ Comprehensive error handling
- ✅ Automatic reconnection logic
- ✅ Clean separation of concerns
- ✅ Logging for debugging
- ✅ Type hints for better code quality
- ✅ Asynchronous message handling
- ✅ Connection status monitoring
- ✅ Message timestamps