#!/bin/bash

echo "Starting WebSocket Chat Application..."
echo "======================================="

# Function to kill processes on exit
cleanup() {
    echo -e "\nShutting down..."
    kill $SERVER_PID 2>/dev/null
    kill $CLIENT_PID 2>/dev/null
    exit 0
}

# Set up trap for cleanup
trap cleanup INT TERM

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Install dependencies if needed
echo "Checking dependencies..."
pip install -r requirements.txt --quiet

# Start the test WebSocket server
echo -e "\nStarting WebSocket server on port 8081..."
python3 test_server.py &
SERVER_PID=$!

# Wait for server to start
sleep 2

# Start the Streamlit app
echo -e "\nStarting Streamlit chat UI..."
streamlit run streamlit_app.py --server.port 8501 &
CLIENT_PID=$!

echo -e "\n======================================="
echo "Chat application is running!"
echo "WebSocket Server: http://localhost:8081"
echo "Streamlit UI: http://localhost:8501"
echo -e "\nPress Ctrl+C to stop all services"
echo "======================================="

# Wait for processes
wait $SERVER_PID $CLIENT_PID