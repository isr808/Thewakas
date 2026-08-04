# ==========================================
# AI Mining Safety Helmet - Software PoC
# Laptop Only (Google Colab)
# ==========================================
# Paste into one Colab cell, or use the full notebook:
# notebooks/AI_Coal_Mine_Safety_PoC.ipynb
#
# Tip for pitching: Runtime -> Run all, then View -> Show/hide code

try:
    get_ipython().run_line_magic("pip", "install -q pandas numpy matplotlib scikit-learn")
except Exception:
    pass

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

np.random.seed(42)
n = 1200  # 1000+ readings

# -------------------------------
# Step 1: Generate Simulated Data
# -------------------------------
timestamps = pd.date_range(start="2026-01-01 08:00:00", periods=n, freq="30s")

CH4 = np.random.normal(0.12, 0.04, n)  # % vol
CO = np.random.normal(8, 3, n)         # ppm
CO2 = np.random.normal(800, 120, n)    # ppm

t = np.arange(n)
CH4 = np.clip(CH4 + 0.01 * np.sin(2 * np.pi * t / 240), 0.01, None)
CO = np.clip(CO + 1.5 * np.sin(2 * np.pi * t / 180), 0.5, None)
CO2 = np.clip(CO2 + 40 * np.sin(2 * np.pi * t / 300), 400, None)


def apply_ramp(series, start_i, length, peak):
    end = min(len(series), start_i + length)
    half = (end - start_i) // 2
    if half < 2:
        return series
    up = np.linspace(0, peak, half)
    down = np.linspace(peak, 0, end - start_i - half)
    out = series.copy()
    out[start_i:end] = out[start_i:end] + np.concatenate([up, down])
    return out


# Gradual hazards (early-detection friendly)
CH4 = apply_ramp(CH4, 280, 140, peak=0.95)          # methane seep
CO = apply_ramp(CO, 620, 140, peak=55)              # combustion / CO
CO2 = apply_ramp(CO2, 620, 140, peak=2200)
CO2 = apply_ramp(CO2, 900, 150, peak=9500)          # poor ventilation
CH4 = apply_ramp(CH4, 900, 150, peak=0.55)

df = pd.DataFrame({
    "Timestamp": timestamps,
    "CH4": np.round(CH4, 3),
    "CO": np.round(CO, 1),
    "CO2": np.round(CO2, 0),
})
df.to_csv("mining_gas_data.csv", index=False)
print("Dataset created successfully!", len(df), "readings")
print(df.head())

# -------------------------------
# Step 2: Read Dataset
# -------------------------------
data = pd.read_csv("mining_gas_data.csv", parse_dates=["Timestamp"])
X = data[["CH4", "CO", "CO2"]]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# -------------------------------
# Step 3: Train Isolation Forest
# -------------------------------
model = IsolationForest(contamination=0.05, random_state=42, n_estimators=200)
model.fit(X_scaled)
data["Prediction"] = model.predict(X_scaled)  # 1 normal, -1 anomaly
data["anomaly_score"] = np.round(-model.decision_function(X_scaled), 4)

# -------------------------------
# Step 4: Create Status Labels
# -------------------------------
WARN_CH4, CRIT_CH4 = 0.50, 1.00
WARN_CO, CRIT_CO = 25.0, 50.0
WARN_CO2, CRIT_CO2 = 5000.0, 10000.0


def classify(row):
    if row["CH4"] >= CRIT_CH4 or row["CO"] >= CRIT_CO or row["CO2"] >= CRIT_CO2:
        return "🔴 Critical"
    if row["Prediction"] == -1 or row["CH4"] >= WARN_CH4 or row["CO"] >= WARN_CO or row["CO2"] >= WARN_CO2:
        return "🟡 Warning"
    return "🟢 Safe"


data["Status"] = data.apply(classify, axis=1)
print("\nStatus Counts:\n", data["Status"].value_counts())
print("\nSample Output:\n", data[["Timestamp", "CH4", "CO", "CO2", "Status"]].head(20))

# -------------------------------
# Step 5: Plot Results
# -------------------------------
plt.figure(figsize=(14, 6))
plt.plot(data["CH4"], label="CH₄")
plt.plot(data["CO"] / 20, label="CO (scaled)")
plt.plot(data["CO2"] / 300, label="CO₂ (scaled)")
anomalies = data[data["Prediction"] == -1]
plt.scatter(anomalies.index, anomalies["CH4"], color="red", s=60, label="Detected Anomalies")
plt.title("AI Mining Safety Helmet - Gas Monitoring")
plt.xlabel("Time")
plt.ylabel("Gas Values (Scaled)")
plt.legend()
plt.show()

# -------------------------------
# Step 6: Save Results
# -------------------------------
data.to_csv("mining_gas_results.csv", index=False)
print("\nResults saved as mining_gas_results.csv")
print("\nSoftware Proof of Concept Completed!")
print("This demonstrates AI-based anomaly detection using simulated CH₄, CO and CO₂ data.")
print("Future work: Integrate helmet gas sensors, ESP32, wireless communication, and a central monitoring dashboard.")
