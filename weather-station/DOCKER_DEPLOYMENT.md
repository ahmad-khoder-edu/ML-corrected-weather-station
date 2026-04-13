# Docker Deployment Guide

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Arduino connected (optional for simulation mode)

### Deploy with Docker

1. **Build and start the container:**
```bash
docker-compose up --build
```

2. **Access the web interface:**
```
http://localhost:3000
```

### Docker Features

- **Automatic Arduino Detection**: Detects Arduino on `/dev/ttyUSB0` or `/dev/ttyACM0`
- **Simulation Mode**: If no Arduino is connected, runs in simulation mode with null sensor data
- **Persistent Data**: LED states are preserved across container restarts
- **Real-time Updates**: Server-Sent Events for live sensor data

### Container Components

- **Apache + PHP**: Web server and API
- **Python Bridge**: Serial communication with Arduino
- **Volume Mounts**: Live code updates without rebuilding

### Development Mode

For development with live code updates:

```bash
docker-compose up --build
```

Code changes in:
- `switch control system/src/` - Web interface
- `arduino/` - Python bridge code

### Production Mode

For production deployment:

```bash
docker-compose up -d --build
```

### Troubleshooting

#### Arduino Not Detected
If no Arduino is connected, the system automatically enters simulation mode:
- Sensor readings show "No data"
- LED controls still work via web interface
- Status shows "Simulation mode"

#### Permission Issues
If Docker can't access USB devices:

```bash
sudo usermod -a -G dialout $USER
# Then logout and login again
```

#### Manual Arduino Connection
To connect Arduino after container starts:

```bash
docker-compose exec weather-station python3 /app/arduino/weather_station_bridge.py
```

### Environment Variables

Create `.env` file for custom configuration:

```bash
# HTTP_PORT=3000  # Default port
# PYTHONUNBUFFERED=1  # Python output buffering
```

### Logs

View container logs:

```bash
docker-compose logs -f weather-station
```

### Stopping the Container

```bash
docker-compose down
```

### Data Persistence

LED states are stored in `switches.json` and persist across container restarts.

### Architecture

```
Docker Container:
├── Apache (Port 80) → Host Port 3000
├── PHP Web Interface
├── Python Bridge
├── Arduino Communication (via USB devices)
└── JSON State Storage
```

### Security Notes

- Container runs in non-privileged mode
- Only necessary USB devices are mounted
- No external network access required
- All communication stays within container
