import serial
import serial.tools.list_ports
import sys
import time
import json
import os
import signal
import threading
from datetime import datetime

def signal_handler(sig, frame):
    print('\nClosing serial port...')
    if 'ser' in globals() and ser.is_open:
        ser.close()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def find_arduino():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        description = port.description.lower()
        if ("arduino" in description or 
            "ch340" in description or 
            "usb serial" in description.lower() or
            port.device.startswith('/dev/ttyUSB')):
            print(f"Found potential Arduino at {port.device}: {port.description}")
            return port.device
    return None

def read_switches():
    switches_path = os.path.join(os.path.dirname(__file__), '..', 'switch_control_system', 'src', 'switches.json')
    try:
        with open(switches_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find switches.json at {switches_path}")
        return None
    except json.JSONDecodeError:
        print("Error: Invalid JSON in switches.json")
        return None

def save_data(data):
    switches_path = os.path.join(os.path.dirname(__file__), '..', 'switch_control_system', 'src', 'switches.json')
    try:
        with open(switches_path, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Error saving data: {e}")

def parse_arduino_data(line):
    """Parse data coming from Arduino"""
    line = line.strip()
    
    if line.startswith("LEDS:"):
        # Format: LEDS:1,0,1
        states = line[5:].split(',')
        return {
            'type': 'leds',
            'led1': states[0] == '1',
            'led2': states[1] == '1',
            'led3': states[2] == '1'
        }
    elif line.startswith("{"):
        # JSON format: {"raw":value,"t":temp,"h":humidity,"r":resistance}
        try:
            data = json.loads(line)
            return {
                'type': 'sensors',
                'humidity': data.get('h'),
                'temperature': data.get('t'),
                'water_level': data.get('raw'),
                'resistance': data.get('r')
            }
        except json.JSONDecodeError:
            return None
    elif line.startswith("SENSORS:"):
        # Legacy format: SENSORS:65.2,23.5,45 or SENSORS:null,null,null
        values = line[8:].split(',')
        
        def parse_value(val):
            if val.strip().lower() == 'null':
                return None
            try:
                if '.' in val:
                    return float(val)
                else:
                    return int(val)
            except ValueError:
                return None
        
        return {
            'type': 'sensors',
            'humidity': parse_value(values[0]),
            'temperature': parse_value(values[1]),
            'water_level': parse_value(values[2])
        }
    return None

def sync_leds_with_file(ser, file_leds, arduino_leds, pending_commands):
    """Sync LED states between file and Arduino with improved conflict resolution"""
    commands = []
    
    print(f"DEBUG: File LEDs - switch1={file_leds['switch1']}, switch2={file_leds['switch2']}, switch3={file_leds['switch3']}")
    print(f"DEBUG: Arduino LEDs - led1={arduino_leds['led1']}, led2={arduino_leds['led2']}, led3={arduino_leds['led3']}")
    
    # Only send commands if there's a real difference and no recent IR activity
    if file_leds['switch1'] != arduino_leds['led1']:
        state = 1 if file_leds['switch1'] else 0
        commands.append(f"SET1:{state}")
        print(f"DEBUG: Need to sync LED1 to {state}")
    
    if file_leds['switch2'] != arduino_leds['led2']:
        state = 1 if file_leds['switch2'] else 0
        commands.append(f"SET2:{state}")
        print(f"DEBUG: Need to sync LED2 to {state}")
    
    if file_leds['switch3'] != arduino_leds['led3']:
        state = 1 if file_leds['switch3'] else 0
        commands.append(f"SET3:{state}")
        print(f"DEBUG: Need to sync LED3 to {state}")
    
    # Send commands with longer delays to prevent overwhelming Arduino
    for cmd in commands:
        pending_commands.append(cmd)  # Track the command we're sending
        print(f"DEBUG: Sending command: {cmd}")
        ser.write((cmd + '\n').encode())
        time.sleep(0.3)  # Increased delay for reliability
        # Wait for Arduino response
        time.sleep(0.2)
        # Remove old commands to keep list small
        if len(pending_commands) > 3:
            pending_commands.pop(0)

def serial_reader(ser, data_lock, sensor_data, ir_activity_tracker, pending_commands, arduino_leds):
    """Thread to read serial data from Arduino"""
    while True:
        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('utf-8', errors='replace').strip()
            except UnicodeDecodeError:
                continue
            if line:
                parsed = parse_arduino_data(line)
                if parsed:
                    with data_lock:
                        if parsed['type'] == 'leds':
                            print(f"DEBUG: Received Arduino LED states: {parsed}")
                            # Update the arduino_leds variable
                            arduino_leds['led1'] = parsed['led1']
                            arduino_leds['led2'] = parsed['led2'] 
                            arduino_leds['led3'] = parsed['led3']
                            
                            # Update IR activity tracker
                            ir_activity_tracker['last_activity'] = time.time()
                            
                            # Only update file if this wasn't a response to our own command
                            current_data = read_switches()
                            if current_data:
                                # Check if Arduino state matches any pending command we just sent
                                is_expected_response = False
                                if pending_commands:
                                    latest_cmd = pending_commands[-1]
                                    if 'SET1:' in latest_cmd and parsed['led1'] == (latest_cmd.split(':')[1] == '1'):
                                        is_expected_response = True
                                    elif 'SET2:' in latest_cmd and parsed['led2'] == (latest_cmd.split(':')[1] == '1'):
                                        is_expected_response = True
                                    elif 'SET3:' in latest_cmd and parsed['led3'] == (latest_cmd.split(':')[1] == '1'):
                                        is_expected_response = True
                                
                                print(f"DEBUG: Is expected response: {is_expected_response}")
                                # Only update file if it's an IR remote change (not our own command response)
                                needs_update = (
                                    not is_expected_response and
                                    (current_data['switch1'] != parsed['led1'] or
                                     current_data['switch2'] != parsed['led2'] or
                                     current_data['switch3'] != parsed['led3'])
                                )
                                if needs_update:
                                    current_data['switch1'] = parsed['led1']
                                    current_data['switch2'] = parsed['led2']
                                    current_data['switch3'] = parsed['led3']
                                    save_data(current_data)
                                    print(f"Updated LED states from IR remote: {parsed}")
                        
                        elif parsed['type'] == 'sensors':
                            # Update sensor data
                            sensor_data.update(parsed)
                            sensor_data['last_update'] = datetime.now().isoformat()
                            print(f"Sensors: Humidity={parsed['humidity']}%, "
                                  f"Temperature={parsed['temperature']}°C, "
                                  f"Water={parsed['water_level']}%")
        time.sleep(0.1)

def main():
    port = find_arduino()
    if port is None:
        print("Error: No Arduino found")
        sys.exit(1)

    print(f"Using port: {port}")
    try:
        ser = serial.Serial(port, 9600, timeout=1)
        time.sleep(2)
    except serial.SerialException as e:
        print(f"Error opening serial port: {e}")
        sys.exit(1)

    # Thread-safe data storage
    data_lock = threading.Lock()
    sensor_data = {
        'humidity': 0.0,
        'temperature': 0.0,
        'water_level': 0,
        'resistance': 0.0,
        'last_update': None
    }
    
    # IR activity tracker
    ir_activity_tracker = {'last_activity': 0}
    
    # Track our own commands to avoid treating responses as IR changes
    pending_commands = []

    # Main loop to sync web switches with Arduino
    last_sync_time = 0
    arduino_leds = {'led1': False, 'led2': False, 'led3': False}

    # Start serial reader thread
    reader_thread = threading.Thread(target=serial_reader, args=(ser, data_lock, sensor_data, ir_activity_tracker, pending_commands, arduino_leds))
    reader_thread.daemon = True
    reader_thread.start()
    
    while True:
        current_time = time.time()
        
        # Read switches from file every 2 seconds (reduced frequency)
        if current_time - last_sync_time >= 2.0:
            switches = read_switches()
            if switches:
                # Only sync if no recent IR activity (within last 3 seconds)
                if current_time - ir_activity_tracker['last_activity'] > 3.0:
                    sync_leds_with_file(ser, switches, arduino_leds, pending_commands)
                last_sync_time = current_time
        
        # Save sensor data to file periodically
        with data_lock:
            if sensor_data['last_update']:
                current_data = read_switches()
                if current_data:
                    current_data['sensors'] = {
                        'humidity': sensor_data['humidity'],
                        'temperature': sensor_data['temperature'],
                        'water_level': sensor_data['water_level'],
                        'resistance': sensor_data.get('resistance', 0.0),
                        'last_update': sensor_data['last_update']
                    }
                    save_data(current_data)
        
        time.sleep(0.5)

if __name__ == "__main__":
    main()
