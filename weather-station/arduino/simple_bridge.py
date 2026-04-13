import serial
import serial.tools.list_ports
import json
import os
import time

def find_arduino():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if "USB Serial" in port.description:
            return port.device
    return None

def read_switches():
    switches_path = os.path.join(os.path.dirname(__file__), '..', 'switch_control_system', 'src', 'switches.json')
    try:
        with open(switches_path, 'r') as f:
            return json.load(f)
    except:
        return {
            'switch1': False, 
            'switch2': False, 
            'switch3': False,
            'sensors': {
                'humidity': 0.0,
                'temperature': 0.0,
                'water_level': 0,
                'last_update': None
            }
        }

def save_data(data):
    switches_path = os.path.join(os.path.dirname(__file__), '..', 'switch_control_system', 'src', 'switches.json')
    try:
        with open(switches_path, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Error saving data: {e}")

port = find_arduino()
if port is None:
    print("Error: No Arduino found")
    exit(1)

print(f"Using port: {port}")
try:
    ser = serial.Serial(port, 9600, timeout=1)
    time.sleep(2)
except serial.SerialException as e:
    print(f"Error opening serial port: {e}")
    exit(1)

last_sync_time = 0
arduino_leds = {'led1': False, 'led2': False, 'led3': False}

while True:
    current_time = time.time()
    
    # Read Arduino data
    if ser.in_waiting > 0:
        line = ser.readline().decode('utf-8').strip()
        if line:
            print(f"Arduino: {line}")
            if line.startswith("LEDS:"):
                states = line[5:].split(',')
                arduino_leds = {
                    'led1': states[0] == '1',
                    'led2': states[1] == '1', 
                    'led3': states[2] == '1'
                }
                
                # Update file with Arduino states
                current_data = read_switches()
                current_data['switch1'] = arduino_leds['led1']
                current_data['switch2'] = arduino_leds['led2']
                current_data['switch3'] = arduino_leds['led3']
                save_data(current_data)
                
            elif line.startswith("SENSORS:"):
                values = line[8:].split(',')
                current_data = read_switches()
                
                # Preserve existing sensor data if new values are null
                existing_sensors = current_data.get('sensors', {})
                
                current_data['sensors'] = {
                    'humidity': float(values[0]) if values[0] != 'null' else existing_sensors.get('humidity'),
                    'temperature': float(values[1]) if values[1] != 'null' else existing_sensors.get('temperature'),
                    'water_level': int(values[2]) if values[2] != 'null' else existing_sensors.get('water_level'),
                    'last_update': time.strftime('%Y-%m-%dT%H:%M:%S')
                }
                save_data(current_data)
    
    # Sync web changes to Arduino every 3 seconds
    if current_time - last_sync_time >= 3.0:
        switches = read_switches()
        if switches:
            if switches['switch1'] != arduino_leds['led1']:
                cmd = f"SET1:{1 if switches['switch1'] else 0}"
                ser.write((cmd + '\n').encode()
)
                time.sleep(0.2)
            if switches['switch2'] != arduino_leds['led2']:
                cmd = f"SET2:{1 if switches['switch2'] else 0}"
                ser.write((cmd + '\n').encode())
                time.sleep(0.2)
            if switches['switch3'] != arduino_leds['led3']:
                cmd = f"SET3:{1 if switches['switch3'] else 0}"
                ser.write((cmd + '\n').encode())
                time.sleep(0.2)
        last_sync_time = current_time
    
    time.sleep(0.5)
