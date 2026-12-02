
import pandas as pd
import random

# ==========================================
# 1. GENERATE POWER GRID DATASET
# ==========================================

data = []

for i in range(1000):

    load = random.uniform(10, 100)
    temperature = random.uniform(20, 100)
    voltage = random.uniform(180, 250)
    age = random.randint(1, 40)

    # Calculate failure risk
    risk = 0

    if load > 80:
        risk += 1

    if temperature > 75:
        risk += 1

    if voltage < 195:
        risk += 1

    if age > 25:
        risk += 1

    # Assign failure label
    failure = 1 if risk >= 2 else 0

    data.append([
        load,
        temperature,
        voltage,
        age,
        failure
    ])

# ==========================================
# 2. CREATE DATAFRAME
# ==========================================

df = pd.DataFrame(data, columns=[
    "Load",
    "Temperature",
    "Voltage",
    "Age",
    "Failure"
])

# ==========================================
# 3. SAVE DATASET
# ==========================================

df.to_csv("power_grid_dataset.csv", index=False)

print("AI Training Dataset Created Successfully!")

print("\nDataset Preview:")
print(df.head())

print("\nTotal Records:", len(df))

print("\nFailure Distribution:")
print(df["Failure"].value_counts())
