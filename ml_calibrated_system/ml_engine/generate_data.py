import pandas as pd
import numpy as np

# Set random seed for reproducibility
np.random.seed(42)

# Generate 10000 samples
n_samples = 10000

# Generate true_level (0-100)
true_level = np.random.uniform(0, 100, n_samples)

# Generate temperature (15-45°C)
temperature = np.random.uniform(15, 45, n_samples)

# Generate humidity (20-90%)
humidity = np.random.uniform(20, 90, n_samples)

# Generate water conductivity factor (0.5-2.0, simulating different water types)
# Lower values = less conductive (distilled water), Higher = more conductive (salt water)
water_conductivity = np.random.uniform(0.5, 2.0, n_samples)

# Calculate internal resistance based on temperature and water conductivity
# Base resistance decreases with higher temperature and higher conductivity
# Typical range: 1kΩ to 100kΩ depending on conditions
base_resistance = 50000 / water_conductivity  # Base resistance in ohms
temp_effect = np.exp((temperature - 25) / 10)  # Resistance decreases with temperature
resistance = base_resistance / temp_effect
resistance = np.clip(resistance, 1000, 100000)  # Clip to realistic range (1k-100kΩ)

# Calculate raw_analog based on true_level with drift
# Base mapping: true_level (0-100) to raw_analog (0-1024)
# Add drift: +5 units per 1°C, +2 units per 1% humidity
# Add Gaussian noise
base_analog = (true_level / 100) * 1024
drift = (temperature - 15) * 5 + (humidity - 20) * 2
noise = np.random.normal(0, 10, n_samples)  # Gaussian noise with std=10
raw_analog = base_analog + drift + noise

# Clip to valid ADC range (0-1024)
raw_analog = np.clip(raw_analog, 0, 1024)

# Create DataFrame
df = pd.DataFrame({
    'true_level': true_level,
    'raw_analog': raw_analog,
    'temperature': temperature,
    'humidity': humidity,
    'resistance': resistance
})

# Save to CSV
df.to_csv('sensor_data.csv', index=False)

print(f"Generated {n_samples} samples and saved to sensor_data.csv")
print(f"Data shape: {df.shape}")
print(f"\nData summary:")
print(df.describe())
