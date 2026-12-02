
import joblib
import pandas as pd

# Load trained AI model
model = joblib.load("failure_model.pkl")

# New power line conditions
new_data = pd.DataFrame([
    {
        "Load": 95,
        "Temperature": 90,
        "Voltage": 185,
        "Age": 30
    }
])

# Predict failure
prediction = model.predict(new_data)

# Predict failure probability
probability = model.predict_proba(new_data)[0][1]

print("========== AI POWER GRID FAILURE PREDICTION ==========")

if prediction[0] == 1:
    print("WARNING: High Failure Risk!")
else:
    print("Power Line Status: Normal")

print("Predicted Failure Probability:", round(probability * 100, 2), "%")
