# Weather Station - Quick Start Guide

## 🚀 One-Command Startup

```bash
cd "/home/casio699/uob/iot/weather station"
chmod +x startup_commands.sh
./startup_commands.sh
```

## 📋 Manual Step-by-Step Commands

### 1. Stop Existing Services
```bash
pkill -f weather_station_bridge.py
pkill -f simple_bridge.py
pkill -f "php -S 127.0.0.1:3002"
cd "/home/casio699/uob/iot/weather station"
docker-compose down
```

### 2. Start Docker Container
```bash
cd "/home/casio699/uob/iot/weather station"
docker-compose up -d
```

### 3. Start Python Bridge
```bash
cd "/home/casio699/uob/iot/weather station/arduino"
python3 weather_station_bridge.py &
```

### 4. Verify System Status
```bash
# Check web interface
curl -s http://localhost:3001/?api | jq .

# Check Arduino connection
ps aux | grep weather_station_bridge.py

# Test switch control
curl -s -X POST -H "Content-Type: application/json" \
  -d '{"switch":"switch1","state":true}' \
  http://localhost:3001/ | jq .
```

## 🎯 Access Points

- **Web Interface**: http://localhost:3001
- **API Endpoint**: http://localhost:3001/?api
- **Real-time Stream**: http://localhost:3001/?stream=1

## 🛑 Stop Commands

```bash
# Stop everything
pkill -f weather_station_bridge.py
cd "/home/casio699/uob/iot/weather station"
docker-compose down

# Or use the script
./startup_commands.sh
# Press Ctrl+C to stop monitoring, then run:
pkill -f weather_station_bridge.py && docker-compose down
```

## 🔧 Troubleshooting

### If Arduino not found:
```bash
# Check Arduino connection
ls -la /dev/ttyUSB*
cd "/home/casio699/uob/iot/weather station"
pio device monitor
```

### If web interface not accessible:
```bash
# Check Docker status
docker-compose ps
docker-compose logs weather-station
```

### If switches not working:
```bash
# Ensure correct bridge is running
ps aux | grep weather_station_bridge.py
# Should show weather_station_bridge.py (NOT simple_bridge.py)
```

## 📊 System Status Commands

```bash
# Full system status
curl -s http://localhost:3001/?api | jq .

# Toggle LED1 (test)
curl -s -X POST -H "Content-Type: application/json" \
  -d '{"switch":"switch1","state":true}' \
  http://localhost:3001/ | jq .

# Check current JSON state
cat "/home/casio699/uob/iot/weather station/switch_control_system/src/switches.json"
```

## ⚡ Quick Test Sequence

```bash
# Test all switches
curl -s -X POST -H "Content-Type: application/json" -d '{"switch":"switch1","state":true}' http://localhost:3001/
curl -s -X POST -H "Content-Type: application/json" -d '{"switch":"switch2","state":true}' http://localhost:3001/
curl -s -X POST -H "Content-Type: application/json" -d '{"switch":"switch3","state":true}' http://localhost:3001/

# Turn off all switches
curl -s -X POST -H "Content-Type: application/json" -d '{"switch":"switch1","state":false}' http://localhost:3001/
curl -s -X POST -H "Content-Type: application/json" -d '{"switch":"switch2","state":false}' http://localhost:3001/
curl -s -X POST -H "Content-Type: application/json" -d '{"switch":"switch3","state":false}' http://localhost:3001/
```

## 📁 Important File Locations

- **Arduino Code**: `/home/casio699/uob/iot/weather station/src/main.cpp`
- **Python Bridge**: `/home/casio699/uob/iot/weather station/arduino/weather_station_bridge.py`
- **Web Interface**: `/home/casio699/uob/iot/weather station/switch_control_system/src/index.php`
- **State Storage**: `/home/casio699/uob/iot/weather station/switch_control_system/src/switches.json`
- **Docker Config**: `/home/casio699/uob/iot/weather station/docker-compose.yml`
