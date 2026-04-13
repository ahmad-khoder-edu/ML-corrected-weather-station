import json
import time
import os
from pathlib import Path

# Configuration
SWITCHES_JSON_PATH = '../../weather-station/switch_control_system/src/switches.json'
LIVE_DATA_JSON_PATH = '../src/live_data.json'
MODEL_CONFIG_PATH = '../ml_engine/model_config.json'
POLL_INTERVAL = 0.5  # Seconds between checks

def load_model_config():
    """Load ML model coefficients from JSON file."""
    try:
        with open(MODEL_CONFIG_PATH, 'r') as f:
            config = json.load(f)
        return config['intercept'], config['coefficients']
    except FileNotFoundError:
        print(f"Warning: {MODEL_CONFIG_PATH} not found. Using default coefficients.")
        return 0.0, {'raw_analog': 0.1, 'temperature': -0.05, 'humidity': -0.02, 'resistance': -0.0001}
    except Exception as e:
        print(f"Error loading model config: {e}")
        return 0.0, {'raw_analog': 0.1, 'temperature': -0.05, 'humidity': -0.02, 'resistance': -0.0001}

def calculate_calibrated_level(raw_analog, temperature, humidity, resistance, intercept, coefficients):
    """
    Calculate calibrated level using Multiple Linear Regression equation:
    y = β0 + β1*x1 + β2*x2 + β3*x3 + β4*x4
    """
    calibrated = (intercept + 
                  coefficients['raw_analog'] * raw_analog +
                  coefficients['temperature'] * temperature +
                  coefficients['humidity'] * humidity +
                  coefficients['resistance'] * resistance)
    return max(0, min(100, calibrated))  # Clamp to 0-100 range

def read_switches_json():
    """Read data from switches.json."""
    try:
        with open(SWITCHES_JSON_PATH, 'r') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print(f"Error: {SWITCHES_JSON_PATH} not found")
        return None
    except json.JSONDecodeError as e:
        print(f"Error parsing switches.json: {e}")
        return None
    except Exception as e:
        print(f"Error reading switches.json: {e}")
        return None

def write_live_data_json(raw_data, calibrated_value):
    """Write comprehensive JSON to new project's live_data.json."""
    # Extract sensor data from switches.json format
    sensors = raw_data.get('sensors', {})
    
    # Convert water_level to raw_analog (inverse of the mapping)
    # Assuming water_level 0-100 maps to analog 0-1024
    water_level = sensors.get('water_level') or 0
    raw_analog = (water_level / 100) * 1024 if water_level and water_level > 0 else 0
    temperature = sensors.get('temperature') or 25.0
    humidity = sensors.get('humidity') or 50.0
    resistance = sensors.get('resistance') or 50000.0  # Default 50kΩ
    
    # Calculate correction delta
    raw_level = water_level
    correction_delta = calibrated_value - raw_level
    
    comprehensive_data = {
        'timestamp': time.time(),
        'raw_values': {
            'raw_analog': round(raw_analog, 2),
            'temperature': temperature,
            'humidity': humidity,
            'resistance': round(resistance, 2)
        },
        'calibrated_level': round(calibrated_value, 2),
        'correction_delta': round(correction_delta, 2),
        'raw_estimated_level': round(raw_level, 2),
        'source_switches': raw_data
    }
    
    try:
        with open(LIVE_DATA_JSON_PATH, 'w') as f:
            json.dump(comprehensive_data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error writing to live_data.json: {e}")
        return False

def main():
    # Load model coefficients
    intercept, coefficients = load_model_config()
    print(f"Loaded model config - Intercept: {intercept}, Coefficients: {coefficients}")
    
    print(f"JSON Bridge running (Arduino Uno compatible)...")
    print(f"Reading from: {SWITCHES_JSON_PATH}")
    print(f"Writing to: {LIVE_DATA_JSON_PATH}")
    print(f"Poll interval: {POLL_INTERVAL}s")
    print("Press Ctrl+C to stop.")
    
    last_data = None
    
    try:
        while True:
            # Read from switches.json
            data = read_switches_json()
            
            if data:
                # Check if data has changed (compare last_update timestamp)
                current_update = data.get('sensors', {}).get('last_update', '')
                if current_update != last_data:
                    sensors = data.get('sensors', {})
                    
                    # Extract values (handle null values)
                    water_level = sensors.get('water_level') or 0
                    temperature = sensors.get('temperature') or 25.0  # Default to room temp
                    humidity = sensors.get('humidity') or 50.0  # Default to 50%
                    resistance = sensors.get('resistance') or 50000.0  # Default 50kΩ
                    
                    # Convert to raw_analog for ML calculation
                    raw_analog = (water_level / 100) * 1024 if water_level and water_level > 0 else 0
                    
                    # Calculate calibrated level
                    calibrated_level = calculate_calibrated_level(
                        raw_analog, temperature, humidity, resistance, intercept, coefficients
                    )
                    
                    # Write to live_data.json
                    if write_live_data_json(data, calibrated_level):
                        status = sensors.get('status', '')
                        status_prefix = f"[{status}] " if status else ""
                        print(f"✓ {status_prefix}Water: {water_level}%, Temp: {temperature}°C, Hum: {humidity}%, Res: {resistance:.0f}Ω -> Calibrated: {calibrated_level:.2f}%")
                    
                    last_data = current_update
            
            time.sleep(POLL_INTERVAL)
            
    except KeyboardInterrupt:
        print("\nStopping JSON Bridge...")
        print("Bridge closed.")

if __name__ == "__main__":
    main()
