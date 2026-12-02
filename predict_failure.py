
import joblib
import pandas as pd

# Load trained model
model = joblib.load("power_grid_model.pkl")

# Get power grid details
capacity = float(input("Enter power station capacity (MW): "))
demand = float(input("Enter electricity demand (MW): "))
temperature = float(input("Enter temperature (C): "))

# Prepare input
new_data = pd.DataFrame([{
    "capacity": capacity,
    "demand": demand,
    "temperature": temperature
}])

# Predict failure
prediction = model.predict(new_data)

probability = model.predict_proba(new_data)

print("\n========== POWER GRID PREDICTION ==========")

if prediction[0] == 1:
    print("WARNING: Power Grid Failure Risk Detected!")
else:
    print("Power Grid Status: Normal")

print("Failure Probability:", round(probability[0][1] * 100, 2), "%")
