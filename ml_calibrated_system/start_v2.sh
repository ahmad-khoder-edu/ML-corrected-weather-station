#!/bin/bash

# ML Calibrated System - Startup Script
# This script starts both the old and new projects simultaneously

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
OLD_PROJECT_DIR="$SCRIPT_DIR/../weather-station"
NEW_PROJECT_DIR="$SCRIPT_DIR/src"
BRIDGE_DIR="$SCRIPT_DIR/bridge"

# Mode selection - always use JSON bridge mode
MODE="json"

# Process IDs
OLD_PID=""
NEW_PID=""
BRIDGE_PID=""

# Cleanup function for SIGINT
cleanup() {
    echo -e "\n${YELLOW}Shutting down all processes...${NC}"
    
    if [ ! -z "$OLD_PID" ]; then
        echo -e "${BLUE}Stopping weather-station system (PID: $OLD_PID)...${NC}"
        kill $OLD_PID 2>/dev/null
        # Also cleanup docker and bridge processes from weather-station
        cd "$OLD_PROJECT_DIR"
        docker-compose down 2>/dev/null || true
        pkill -f weather_station_bridge.py 2>/dev/null || true
    fi
    
    if [ ! -z "$NEW_PID" ]; then
        echo -e "${BLUE}Stopping new ML project PHP server (PID: $NEW_PID)...${NC}"
        kill $NEW_PID 2>/dev/null
    fi
    
    if [ ! -z "$BRIDGE_PID" ]; then
        echo -e "${BLUE}Stopping json_bridge.py (PID: $BRIDGE_PID)...${NC}"
        kill $BRIDGE_PID 2>/dev/null
    fi
    
    echo -e "${GREEN}All processes stopped.${NC}"
    exit 0
}

# Set trap for SIGINT (Ctrl+C)
trap cleanup SIGINT

# Check if directories exist
if [ ! -d "$OLD_PROJECT_DIR" ]; then
    echo -e "${RED}Error: Old project directory not found at $OLD_PROJECT_DIR${NC}"
    exit 1
fi

if [ ! -d "$NEW_PROJECT_DIR" ]; then
    echo -e "${RED}Error: New project directory not found at $NEW_PROJECT_DIR${NC}"
    exit 1
fi

if [ ! -d "$BRIDGE_DIR" ]; then
    echo -e "${RED}Error: Bridge directory not found at $BRIDGE_DIR${NC}"
    exit 1
fi

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  ML Calibrated System v2.0${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Use JSON bridge for switches.json to live_data.json bridging
echo -e "${BLUE}� JSON BRIDGE MODE${NC} - Bridging switches.json to live_data.json"
BRIDGE_SCRIPT="json_bridge.py"
MODE_DESC="JSON Bridge"
echo ""

# Start weather-station system
echo -e "${BLUE}Starting weather-station system...${NC}"
cd "$OLD_PROJECT_DIR"
bash start.sh &
OLD_PID=$!
sleep 5

# Check if weather-station started successfully
if ps -p $OLD_PID > /dev/null; then
    echo -e "${GREEN}✓ Weather-station system running (PID: $OLD_PID)${NC}"
else
    echo -e "${RED}✗ Failed to start weather-station system${NC}"
    cleanup
    exit 1
fi

# Start new ML project PHP server on Port 3003
echo -e "${BLUE}Starting new ML project PHP server on Port 3003...${NC}"
cd "$SCRIPT_DIR"
php -S localhost:3003 > /dev/null 2>&1 &
NEW_PID=$!
sleep 2

# Check if new server started successfully
if ps -p $NEW_PID > /dev/null; then
    echo -e "${GREEN}✓ New ML project server running (PID: $NEW_PID)${NC}"
else
    echo -e "${RED}✗ Failed to start new ML project server${NC}"
    cleanup
    exit 1
fi

# Start bridge
echo -e "${BLUE}Starting $MODE_DESC bridge ($BRIDGE_SCRIPT)...${NC}"
cd "$BRIDGE_DIR"
python3 $BRIDGE_SCRIPT &
BRIDGE_PID=$!
sleep 2

# Check if bridge started successfully
if ps -p $BRIDGE_PID > /dev/null; then
    echo -e "${GREEN}✓ $MODE_DESC bridge running (PID: $BRIDGE_PID)${NC}"
else
    echo -e "${YELLOW}⚠ Bridge may have exited${NC}"
    BRIDGE_PID=""
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  All Services Started Successfully${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}📊 PORTS & ACCESS:${NC}"
echo -e "  ${BLUE}Weather Station System:${NC}      http://localhost:3001"
echo -e "  ${BLUE}New ML Project (Dashboard):${NC}    http://localhost:3003"
echo ""
echo -e "${YELLOW}🔬 DATA FLOW:${NC}"
echo -e "  1. Weather Station writes to switches.json"
echo -e "  2. JSON Bridge reads switches.json and applies ML calibration"
echo -e "  3. JSON Bridge writes calibrated data to live_data.json"
echo -e "  4. ML Dashboard reads from live_data.json"
echo ""
echo -e "${YELLOW}💡 KEY METRICS TO OBSERVE:${NC}"
echo -e "  - Temperature drift: +5 units per °C increase"
echo -e "  - Humidity drift: +2 units per % increase"
echo -e "  - ML model compensates for these drifts automatically"
echo ""
echo -e "${YELLOW}⚙️  PROCESS IDs:${NC}"
echo -e "  Weather Station:  $OLD_PID"
echo -e "  New Project PHP:  $NEW_PID"
echo -e "  JSON Bridge:      $BRIDGE_PID"
echo ""
echo -e "${RED}Press Ctrl+C to stop all services${NC}"
echo ""

# Keep script running
while true; do
    # Check if processes are still running
    if [ ! -z "$OLD_PID" ] && ! ps -p $OLD_PID > /dev/null; then
        echo -e "${RED}Weather-station system died! Restarting...${NC}"
        cd "$OLD_PROJECT_DIR"
        bash start.sh &
        OLD_PID=$!
    fi
    
    if [ ! -z "$NEW_PID" ] && ! ps -p $NEW_PID > /dev/null; then
        echo -e "${RED}New ML project server died! Restarting...${NC}"
        cd "$SCRIPT_DIR"
        php -S localhost:3003 > /dev/null 2>&1 &
        NEW_PID=$!
    fi
    
    if [ ! -z "$BRIDGE_PID" ] && ! ps -p $BRIDGE_PID > /dev/null; then
        echo -e "${YELLOW}JSON bridge exited unexpectedly. Restarting...${NC}"
        cd "$BRIDGE_DIR"
        python3 json_bridge.py &
        BRIDGE_PID=$!
    fi
    
    sleep 5
done
