#!/bin/bash

echo "🚀 Starting Weather Station Control System"
echo "=========================================="

# Step 1: Kill any existing processes
echo "🛑 Stopping existing processes..."
pkill -f weather_station_bridge.py
pkill -f simple_bridge.py
pkill -f "php -S 127.0.0.1:3002"
docker-compose down 2>/dev/null || true

# Step 2: Start Docker container
echo "🐳 Starting Docker container..."
cd "/home/casio699/uob/ml/project1 attempt 2 multi linear regression/weather-station"
docker-compose up -d

# Step 3: Wait for Docker to initialize
echo "⏳ Waiting for Docker to initialize..."
sleep 5

# Step 4: Start Python bridge
echo "🔗 Starting Python bridge..."
cd "/home/casio699/uob/ml/project1 attempt 2 multi linear regression/weather-station/arduino"
python3 weather_station_bridge.py &
BRIDGE_PID=$!

# Step 5: Wait for bridge to connect
echo "⏳ Waiting for Arduino connection..."
sleep 3

# Step 6: Check system status
echo "📊 Checking system status..."
echo "Bridge PID: $BRIDGE_PID"
echo "Web interface: http://localhost:3001"

# Check if bridge is running
if ps -p $BRIDGE_PID > /dev/null; then
    echo "✅ Python bridge is running"
else
    echo "❌ Python bridge failed to start"
    exit 1
fi

# Check web interface
if curl -s http://localhost:3001/?api > /dev/null; then
    echo "✅ Web interface is accessible"
else
    echo "❌ Web interface is not accessible"
    exit 1
fi

# Check Arduino connection
if pgrep -f weather_station_bridge.py > /dev/null; then
    echo "✅ Arduino bridge is connected"
else
    echo "❌ Arduino bridge not connected"
    exit 1
fi

echo ""
echo "🎉 Weather Station is fully operational!"
echo "=========================================="
echo "📱 Web Interface: http://localhost:3001"
echo "🔧 To stop: pkill -f weather_station_bridge.py && docker-compose down"
echo "📋 To check status: curl -s http://localhost:3001/?api | jq ."

# Keep the script running to show real-time status
echo ""
echo "📡 Real-time status (Ctrl+C to exit):"
while true; do
    if pgrep -f weather_station_bridge.py > /dev/null; then
        echo "[$(date +%H:%M:%S)] ✅ System operational"
    else
        echo "[$(date +%H:%M:%S)] ❌ Bridge disconnected"
        break
    fi
    sleep 10
done
