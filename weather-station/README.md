# Weather Station Control System

An integrated Arduino-based weather station with remote control, LED management, and real-time sensor monitoring.

## Overview

This system combines:
- **IR Remote Control**: Toggle LEDs using remote buttons 1, 2, 3
- **Web Interface**: Control LEDs and view sensor data through a web browser
- **Real-time Sensors**: DHT11 humidity sensor and water level sensor
- **Synchronized State**: JSON file keeps all components in sync

## Hardware Requirements

### Components
- Arduino Uno (or compatible)
- IR Receiver (connected to pin 3)
- 3x LEDs (connected to pins 11, 12, 13)
- DHT11 Humidity & Temperature Sensor (connected to pin 7)
- Water Level Sensor (connected to A0)
- Remote Control (with hex codes documented)
- Jumper wires and breadboard

### Wiring Diagram

```
Arduino Pin 3  -> IR Receiver Signal
Arduino Pin 7  -> DHT11 Data
Arduino Pin A0 -> Water Sensor Signal
Arduino Pin 11 -> LED 1 (+)
Arduino Pin 12 -> LED 2 (+)
Arduino Pin 13 -> LED 3 (+)
Arduino GND    -> All GND connections
Arduino 5V     -> DHT11 VCC, Water Sensor VCC
```

### Remote Control Codes
- Button 1: `0xC` (toggles LED on pin 11)
- Button 2: `0x18` (toggles LED on pin 12)  
- Button 3: `0x5E` (toggles LED on pin 13)

## Software Setup

### 1. Arduino Libraries Required
Install these libraries through Arduino IDE Library Manager:
- `IRremote` by shirriff, version 3.6.1 or later
- `DHT sensor library` by Adafruit, version 1.4.4 or later
- `Adafruit Unified Sensor` by Adafruit, version 1.1.9 or later

### 2. Upload Arduino Code
1. Open `arduino/weather_station.ino` in Arduino IDE
2. Select your Arduino board and port
3. Upload the sketch

### 3. Python Dependencies
```bash
pip install pyserial
```

### 4. Web Server Requirements
- PHP 7.4 or later
- Web server (Apache, Nginx, or PHP built-in server)

## Running the System

### Option 1: Docker Deployment (Recommended)

**Quick Start:**
```bash
docker-compose up --build
```

**Access:** `http://localhost:3000`

**Features:**
- Automatic Arduino detection
- Simulation mode if no Arduino connected
- Persistent data across restarts
- Live code updates

See `DOCKER_DEPLOYMENT.md` for detailed instructions.

### Option 2: Manual Deployment

#### Step 1: Start Web Server
```bash
cd "switch control system/src"
php -S localhost:3000
```

#### Step 2: Start Python Bridge
```bash
cd arduino
python3 weather_station_bridge.py
```

#### Step 3: Access Web Interface
Open your browser and navigate to: `http://localhost:3000`

### Option 3: Native Development

For development without Docker, ensure dependencies are installed:
- PHP 8.2+ with Apache/Nginx
- Python 3 with pyserial
- Arduino IDE for uploading code

## File Structure

```
weather station/
├── arduino/
│   ├── weather_station.ino          # Main Arduino sketch
│   └── weather_station_bridge.py    # Python serial bridge
├── remote-control/
│   ├── arduino.c                     # Original IR remote code
│   └── remoteHEX.md                  # Remote control hex codes
├── switch control system/
│   └── src/
│       ├── index.php                 # Web interface and API
│       ├── styles.css                # CSS styling
│       └── switches.json             # State storage file
└── README.md                         # This documentation
```

## System Architecture

### Data Flow
1. **Arduino** reads sensors and IR remote, controls LEDs
2. **Python Bridge** communicates with Arduino via serial, manages JSON file
3. **Web Interface** reads/writes JSON file, displays real-time data
4. **JSON File** acts as central state storage

### Communication Protocols
- **Arduino ↔ Python**: Serial communication (9600 baud)
- **Python ↔ Web**: File-based JSON exchange
- **Web ↔ Browser**: Server-Sent Events (SSE) for real-time updates

### JSON Data Structure
```json
{
    "switch1": false,
    "switch2": true, 
    "switch3": false,
    "sensors": {
        "humidity": 65.2,
        "temperature": 23.5,
        "water_level": 45,
        "last_update": "2024-03-27T15:30:00.000Z"
    }
}
```

## Features

### LED Control
- **Remote Control**: Buttons 1, 2, 3 toggle respective LEDs
- **Web Interface**: Click switches to toggle LEDs
- **State Synchronization**: All control methods stay in sync

### Sensor Monitoring
- **Humidity**: DHT11 sensor readings (percentage)
- **Temperature**: DHT11 sensor readings (Celsius)
- **Water Level**: Analog water sensor (percentage 0-100)
- **Real-time Updates**: Sensors read every 2 seconds

### Web Interface
- **Live Updates**: Real-time LED and sensor status
- **Responsive Design**: Works on desktop and mobile
- **Status Display**: Shows current system state
- **Auto-reconnect**: Handles connection interruptions

## Troubleshooting

### Common Issues

**Arduino not found:**
- Check USB connection
- Verify correct port in Python script
- Install Arduino drivers if needed

**IR remote not working:**
- Verify IR receiver wiring
- Check remote batteries
- Ensure correct hex codes are used

**Sensors not reading:**
- Check DHT11 wiring (VCC, GND, Data)
- Verify water sensor connections
- Allow 2 seconds for DHT11 stabilization

**Web interface not updating:**
- Ensure Python bridge is running
- Check file permissions on switches.json
- Verify web server is running

### Debug Mode

Enable debug output by modifying the Python script:
```python
# Add at line ~37
print("Debug: Arduino response:", line)
```

## Best Practices Implemented

### Arduino Code
- **Non-blocking loops**: Uses millis() for timing
- **Debouncing**: 1-second delay for IR remote
- **Modular functions**: Separate handling for each component
- **Error handling**: Graceful sensor reading failures

### Python Bridge
- **Thread-safe operations**: Locks for shared data
- **Robust serial handling**: Timeout and error recovery
- **Bidirectional sync**: Arduino ↔ Web state synchronization

### Web Interface
- **Real-time updates**: Server-Sent Events
- **Responsive design**: Mobile-friendly layout
- **Error handling**: Network failure recovery
- **Efficient updates**: Only sends changed data

## Future Enhancements

- **Data logging**: Historical sensor data storage
- **Alerts**: Email/SMS notifications for thresholds
- **Mobile app**: Native mobile application
- **Multiple sensors**: Support for additional sensor types
- **Wireless connectivity**: WiFi/Bluetooth integration

## License

This project is open source. Feel free to modify and distribute according to your needs.



Here's the complete list of commands to run the weather station application:

🚀 Startup Commands
1. Start Web Server
bash
cd "/home/casio699/uob/iot/weather station/switch_control_system/src"
php -S 127.0.0.1:3002
2. Start Python Bridge (in separate terminal)
bash
cd "/home/casio699/uob/iot/weather station/arduino"
python3 simple_bridge.py
3. Access Web Interface
http://127.0.0.1:3002
📋 Complete Startup Sequence
Terminal 1 - Web Server:
bash
cd "/home/casio699/uob/iot/weather station/switch_control_system/src"
php -S 127.0.0.1:3002
Terminal 2 - Python Bridge:
bash
cd "/home/casio699/uob/iot/weather station/arduino"
python3 simple_bridge.py
Browser - Web Interface:
http://127.0.0.1:3002
🔧 Optional: Arduino Upload (if needed)
bash
cd "/home/casio699/uob/iot/weather station"
pio run --target upload
📊 Test Commands
bash
# Check API status
curl -s http://127.0.0.1:3002/?api | jq .
 
# Toggle LED1
curl -s -X POST -H "Content-Type: application/json" \
  -d '{"switch":"switch1","state":true}' \
  http://127.0.0.1:3002/ | jq .
 
# Check current data
cat "/home/casio699/uob/iot/weather station/switch_control_system/src/switches.json"
🛑 Stop Commands
bash
# Stop web server: Ctrl+C in Terminal 1
# Stop Python bridge: Ctrl+C in Terminal 2
# Or kill all processes:
pkill -f "php -S 127.0.0.1:3002"
pkill -f simple_bridge.py
