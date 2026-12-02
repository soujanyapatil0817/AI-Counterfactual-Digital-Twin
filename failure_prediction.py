
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report


# ==========================================
# 1. CREATE SYNTHETIC POWER GRID DATASET
# ==========================================

data = []

for capacity in [50, 60, 70, 100]:

    for utilization in range(20, 101, 5):

        for previous_failure in [0, 1]:

            power_flow = capacity * utilization / 100

            # Synthetic failure rule
            if utilization >= 85 or previous_failure == 1:
                failure = 1
            else:
                failure = 0

            data.append({
                "utilization": utilization,
                "capacity": capacity,
                "power_flow": power_flow,
                "previous_failure": previous_failure,
                "failure": failure
            })


df = pd.DataFrame(data)


# ==========================================
# 2. SEPARATE INPUT AND OUTPUT
# ==========================================

X = df[[
    "utilization",
    "capacity",
    "power_flow",
    "previous_failure"
]]

y = df["failure"]


# ==========================================
# 3. SPLIT DATASET
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)


# ==========================================
# 4. TRAIN RANDOM FOREST MODEL
# ==========================================

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)


# ==========================================
# 5. EVALUATE MODEL
# ==========================================

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\n========== AI MODEL EVALUATION ==========")

print("Total Dataset Records:", len(df))

print("Model Accuracy:", accuracy * 100, "%")

print("\nClassification Report:")

print(classification_report(y_test, predictions))


# ==========================================
# 6. TEST HIGH-RISK TRANSMISSION LINE
# ==========================================

new_data = pd.DataFrame([{
    "utilization": 95,
    "capacity": 100,
    "power_flow": 95,
    "previous_failure": 0
}])

prediction = model.predict(new_data)

probability = model.predict_proba(new_data)[0][1]

print("\n========== FAILURE RISK PREDICTION ==========")

if prediction[0] == 1:

    print("WARNING: High Failure Risk Detected!")

else:

    print("Transmission Line is Stable.")

print("Failure Probability:", round(probability * 100, 2), "%")


# ==========================================
# 7. SAVE TRAINED MODEL
# ==========================================

joblib.dump(model, "failure_model.pkl")

print("\nAI MODEL SAVED SUCCESSFULLY!")

print("File: failure_model.pkl")
