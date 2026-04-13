import pandas as pd
import numpy as np
import json
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# Load the synthetic data
df = pd.read_csv('sensor_data.csv')

# Define features and target
X = df[['raw_analog', 'temperature', 'humidity', 'resistance']]
y = df['true_level']

# Split the data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train the model
model = LinearRegression()
model.fit(X_train, y_train)

# Make predictions
y_pred = model.predict(X_test)

# Calculate metrics
mse = mean_squared_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

# Get model coefficients
intercept = float(model.intercept_)
coefficients = {
    'raw_analog': float(model.coef_[0]),
    'temperature': float(model.coef_[1]),
    'humidity': float(model.coef_[2]),
    'resistance': float(model.coef_[3])
}

# Save model configuration to JSON
model_config = {
    'intercept': intercept,
    'coefficients': coefficients,
    'metrics': {
        'mse': float(mse),
        'r2': float(r2)
    }
}

with open('model_config.json', 'w') as f:
    json.dump(model_config, f, indent=4)

print("Model training completed!")
print(f"Intercept: {intercept:.4f}")
print(f"Coefficients: {coefficients}")
print(f"MSE: {mse:.4f}")
print(f"R² Score: {r2:.4f}")
print("\nModel configuration saved to model_config.json")

# Generate performance report
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

# Residual Plot
residuals = y_test - y_pred
axes[0].scatter(y_pred, residuals, alpha=0.6)
axes[0].axhline(y=0, color='r', linestyle='--')
axes[0].set_xlabel('Predicted Values')
axes[0].set_ylabel('Residuals')
axes[0].set_title('Residual Plot')
axes[0].grid(True, alpha=0.3)

# Feature Importance Bar Chart
feature_names = ['Raw Analog', 'Temperature', 'Humidity', 'Resistance']
feature_values = [abs(coeff) for coeff in coefficients.values()]
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
bars = axes[1].bar(feature_names, feature_values, color=colors)
axes[1].set_xlabel('Features')
axes[1].set_ylabel('Absolute Coefficient Value')
axes[1].set_title('Feature Importance (Absolute Coefficients)')
axes[1].grid(True, alpha=0.3, axis='y')

# Add value labels on bars
for bar, value in zip(bars, feature_values):
    height = bar.get_height()
    axes[1].text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.4f}', ha='center', va='bottom')

plt.tight_layout()
plt.savefig('performance_report.png', dpi=300, bbox_inches='tight')
print("\nPerformance report saved to performance_report.png")
