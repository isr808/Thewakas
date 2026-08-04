#!/usr/bin/env python3
"""Generate the AI Mining Safety Helmet Colab PoC notebook (investor demo)."""

import nbformat as nbf
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

nb = new_notebook()
nb.metadata.update(
    {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.10.0"},
        "colab": {"provenance": [], "toc_visible": True},
    }
)

cells = []


def md(text: str) -> None:
    cells.append(new_markdown_cell(text.strip()))


def code(text: str) -> None:
    cells.append(new_code_cell(text.strip()))


md(
    r"""
# AI Mining Safety Helmet — Software PoC
### Laptop only (Google Colab) · CH₄ · CO · CO₂ · Isolation Forest

**What this proves:** AI can detect abnormal multi-gas behaviour early and label each reading  
🟢 Safe · 🟡 Warning · 🔴 Critical — with a simple Central Monitoring Unit (CMU) view.

No helmet hardware, sensors, ESP32, or cloud required for this demo.
"""
)

md(
    r"""
## Pitch mode (how to present)

1. **Runtime → Run all**
2. Hide code: **View → Show/hide code**
3. Show investors only: charts → alert feed → CMU dashboard → pitch summary

**Add your own test CSV later in Step 7** (`USE_YOUR_DATA = True`).
"""
)

md(r"""## Step 0 — Install & import""")

code(
    r"""
%pip install -q pandas numpy matplotlib scikit-learn

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

plt.rcParams.update({"figure.figsize": (14, 4), "axes.grid": True, "grid.alpha": 0.25})
print("Libraries ready")
"""
)

md(
    r"""
## Step 1 — Generate simulated smart-helmet data (1000+)

Mostly normal mine atmosphere, plus a few **gradually developing** hazard patterns  
(better for an “early detection” pitch than sudden random spikes).
"""
)

code(
    r'''
# ==========================================
# AI Mining Safety Helmet - Software PoC
# Laptop Only (Google Colab)
# ==========================================

np.random.seed(42)
n = 1200  # 1000+ readings

timestamps = pd.date_range(start="2026-01-01 08:00:00", periods=n, freq="30s")

# --- Normal gas readings (healthy mine) ---
CH4 = np.random.normal(0.12, 0.04, n)   # % vol
CO = np.random.normal(8, 3, n)          # ppm
CO2 = np.random.normal(800, 120, n)     # ppm

# Soft normal drift
t = np.arange(n)
CH4 = CH4 + 0.01 * np.sin(2 * np.pi * t / 240)
CO = CO + 1.5 * np.sin(2 * np.pi * t / 180)
CO2 = CO2 + 40 * np.sin(2 * np.pi * t / 300)

CH4 = np.clip(CH4, 0.01, None)
CO = np.clip(CO, 0.5, None)
CO2 = np.clip(CO2, 400, None)


def apply_ramp(series, start_i, length, peak):
    """Gradual rise then fall — developing hazard, not a sudden spike."""
    end = min(len(series), start_i + length)
    half = (end - start_i) // 2
    if half < 2:
        return series
    up = np.linspace(0, peak, half)
    down = np.linspace(peak, 0, end - start_i - half)
    out = series.copy()
    out[start_i:end] = out[start_i:end] + np.concatenate([up, down])
    return out


# Event 1: methane seep
CH4 = apply_ramp(CH4, 280, 140, peak=0.95)
# Event 2: combustion signature (CO + mild CO2)
CO = apply_ramp(CO, 620, 140, peak=55)
CO2 = apply_ramp(CO2, 620, 140, peak=2200)
# Event 3: poor ventilation (CO2 + CH4 drift)
CO2 = apply_ramp(CO2, 900, 150, peak=9500)
CH4 = apply_ramp(CH4, 900, 150, peak=0.55)

df = pd.DataFrame({
    "Timestamp": timestamps,
    "CH4": np.round(CH4, 3),   # % vol
    "CO": np.round(CO, 1),     # ppm
    "CO2": np.round(CO2, 0),   # ppm
    "miner_id": "HELMET-A07",
    "zone": "Longwall Face · Section B",
})

df.to_csv("mining_gas_data.csv", index=False)
print("Dataset created successfully!")
print(f"Readings: {len(df):,}  |  saved: mining_gas_data.csv")
print(df.head())
'''
)

md(r"""## Step 2 — Read dataset & train Isolation Forest""")

code(
    r'''
data = pd.read_csv("mining_gas_data.csv", parse_dates=["Timestamp"])

FEATURE_COLS = ["CH4", "CO", "CO2"]
X = data[FEATURE_COLS]

# Scale features so CH4 (%), CO (ppm), CO2 (ppm) are comparable
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

model = IsolationForest(
    n_estimators=200,
    contamination=0.05,
    random_state=42,
)
model.fit(X_scaled)

# 1 = Normal, -1 = Anomaly
predictions = model.predict(X_scaled)
scores = -model.decision_function(X_scaled)  # higher = more unusual

data["Prediction"] = predictions
data["anomaly_score"] = np.round(scores, 4)

print("Isolation Forest trained")
print("Anomalies flagged:", int((data["Prediction"] == -1).sum()), "/", len(data))
'''
)

md(
    r"""
## Step 3 — Status labels: 🟢 Safe · 🟡 Warning · 🔴 Critical

Fuses AI anomaly flags with illustrative safety thresholds.
"""
)

code(
    r'''
# Illustrative mine-safety thresholds (tune later for real standards)
WARN_CH4, CRIT_CH4 = 0.50, 1.00      # % vol
WARN_CO, CRIT_CO = 25.0, 50.0        # ppm
WARN_CO2, CRIT_CO2 = 5000.0, 10000.0 # ppm

STATUS_SAFE = "🟢 Safe"
STATUS_WARN = "🟡 Warning"
STATUS_CRIT = "🔴 Critical"


def classify(row):
    # Critical if any gas crosses critical threshold
    if row["CH4"] >= CRIT_CH4 or row["CO"] >= CRIT_CO or row["CO2"] >= CRIT_CO2:
        return STATUS_CRIT
    # Warning if AI anomaly OR any warning threshold
    if row["Prediction"] == -1:
        return STATUS_WARN
    if row["CH4"] >= WARN_CH4 or row["CO"] >= WARN_CO or row["CO2"] >= WARN_CO2:
        return STATUS_WARN
    return STATUS_SAFE


def explain(row):
    reasons = []
    if row["CH4"] >= CRIT_CH4:
        reasons.append(f"CH4 critical ({row['CH4']:.2f}%)")
    elif row["CH4"] >= WARN_CH4:
        reasons.append(f"CH4 elevated ({row['CH4']:.2f}%)")
    if row["CO"] >= CRIT_CO:
        reasons.append(f"CO critical ({row['CO']:.0f} ppm)")
    elif row["CO"] >= WARN_CO:
        reasons.append(f"CO elevated ({row['CO']:.0f} ppm)")
    if row["CO2"] >= CRIT_CO2:
        reasons.append(f"CO2 critical ({row['CO2']:.0f} ppm)")
    elif row["CO2"] >= WARN_CO2:
        reasons.append(f"CO2 elevated ({row['CO2']:.0f} ppm)")
    if row["Prediction"] == -1:
        reasons.append("AI abnormal multi-gas pattern")
    return "; ".join(reasons) if reasons else "Normal operating range"


data["Status"] = data.apply(classify, axis=1)
data["alert_reason"] = data.apply(explain, axis=1)

print("Status Counts:\n")
print(data["Status"].value_counts())
print("\nSample Output:\n")
print(data[["Timestamp", "CH4", "CO", "CO2", "Status"]].head(20))
'''
)

md(r"""## Step 4 — Plot gas monitoring + anomalies""")

code(
    r'''
fig, axes = plt.subplots(3, 1, figsize=(15, 10), sharex=True)
fig.suptitle("AI Mining Safety Helmet — Gas Monitoring", fontsize=14, fontweight="bold")

specs = [
    ("CH4", "CH4 Methane (% vol)", WARN_CH4, CRIT_CH4, "#1f77b4"),
    ("CO", "CO Carbon Monoxide (ppm)", WARN_CO, CRIT_CO, "#ff7f0e"),
    ("CO2", "CO2 Carbon Dioxide (ppm)", WARN_CO2, CRIT_CO2, "#2ca02c"),
]
warn_mask = data["Status"] == STATUS_WARN
crit_mask = data["Status"] == STATUS_CRIT

for ax, (col, title, warn, crit, color) in zip(axes, specs):
    ax.plot(data["Timestamp"], data[col], color=color, linewidth=1.1, label=title)
    ax.axhline(warn, color="#c9a227", linestyle="--", label=f"Warning >= {warn}")
    ax.axhline(crit, color="#c0392b", linestyle="--", label=f"Critical >= {crit}")
    ax.scatter(data.loc[warn_mask, "Timestamp"], data.loc[warn_mask, col],
               c="#f1c40f", s=18, zorder=5, label=STATUS_WARN)
    ax.scatter(data.loc[crit_mask, "Timestamp"], data.loc[crit_mask, col],
               c="#e74c3c", s=28, zorder=6, label=STATUS_CRIT)
    ax.set_ylabel(col)
    ax.legend(loc="upper left", fontsize=8, ncol=2)

axes[-1].set_xlabel("Time")
plt.tight_layout()
plt.show()

# Combined overview (similar to your original single plot)
plt.figure(figsize=(14, 5))
plt.plot(data["CH4"], label="CH4 (% vol)")
plt.plot(data["CO"] / 20, label="CO scaled (/20)")
plt.plot(data["CO2"] / 300, label="CO2 scaled (/300)")
anomalies = data[data["Prediction"] == -1]
plt.scatter(anomalies.index, anomalies["CH4"], color="red", s=40, label="AI Anomalies", zorder=5)
plt.title("AI Mining Safety Helmet — Combined Gas Overview")
plt.xlabel("Sample index")
plt.ylabel("Gas values (scaled for overlay)")
plt.legend()
plt.tight_layout()
plt.show()
'''
)

md(r"""## Step 5 — Alert feed (what CMU dispatcher sees)""")

code(
    r'''
def build_alert_feed(df_in: pd.DataFrame, min_window_samples: int = 5) -> pd.DataFrame:
    work = df_in.copy()
    is_alert = work["Status"] != STATUS_SAFE
    work["block"] = (is_alert != is_alert.shift(fill_value=False)).cumsum()
    alerts = work[is_alert]
    if alerts.empty:
        return alerts

    severity = {STATUS_SAFE: 0, STATUS_WARN: 1, STATUS_CRIT: 2}
    rows = []
    for _, block in alerts.groupby("block"):
        peak = block.sort_values("anomaly_score", ascending=False).iloc[0]
        worst = max(block["Status"], key=lambda s: severity[s])
        if len(block) < min_window_samples and worst != STATUS_CRIT:
            continue
        rows.append({
            "Timestamp": peak["Timestamp"],
            "Status": worst,
            "CH4": peak["CH4"],
            "CO": peak["CO"],
            "CO2": peak["CO2"],
            "anomaly_score": peak["anomaly_score"],
            "alert_reason": peak["alert_reason"],
            "samples_in_window": len(block),
        })
    return pd.DataFrame(rows)


alert_feed = build_alert_feed(data)
print("=" * 72)
print("ALERT FEED — Central Monitoring Unit")
print("=" * 72)
if alert_feed.empty:
    print("No alerts.")
else:
    for _, row in alert_feed.iterrows():
        print(
            f"{row['Timestamp']} | {row['Status']}\n"
            f"   CH4={row['CH4']:.2f}%  CO={row['CO']:.0f}ppm  CO2={row['CO2']:.0f}ppm\n"
            f"   -> {row['alert_reason']}\n"
        )
'''
)

md(r"""## Step 6 — Central Monitoring Unit (CMU) dashboard""")

code(
    r'''
def render_cmu_dashboard(df_in: pd.DataFrame, alerts: pd.DataFrame):
    latest = df_in.iloc[-1]
    counts = df_in["Status"].value_counts()
    recent = df_in.tail(20)
    if (recent["Status"] == STATUS_CRIT).any():
        overall = STATUS_CRIT
    elif (recent["Status"] == STATUS_WARN).any():
        overall = STATUS_WARN
    else:
        overall = STATUS_SAFE

    print("+" + "-" * 70 + "+")
    print("|  CENTRAL MONITORING UNIT (CMU)  ·  AI Mining Safety Helmet PoC".ljust(71) + "|")
    print("+" + "-" * 70 + "+")
    print(f"|  Miner: {latest.get('miner_id', 'HELMET-A07')}   Zone: {latest.get('zone', 'Section B')}".ljust(71) + "|")
    print(f"|  Overall (last ~10 min): {overall}".ljust(71) + "|")
    print(
        f"|  Latest: CH4={latest['CH4']:.2f}%  CO={latest['CO']:.0f}ppm  "
        f"CO2={latest['CO2']:.0f}ppm  status={latest['Status']}".ljust(71) + "|"
    )
    print("+" + "-" * 70 + "+")
    print(
        f"Totals -> Safe: {counts.get(STATUS_SAFE, 0)} | "
        f"Warning: {counts.get(STATUS_WARN, 0)} | "
        f"Critical: {counts.get(STATUS_CRIT, 0)}"
    )

    fig = plt.figure(figsize=(15, 8))
    fig.suptitle("CMU Dashboard — AI Early Hazard Detection", fontsize=15, fontweight="bold")

    ax1 = fig.add_subplot(2, 2, 1)
    labels = [STATUS_SAFE, STATUS_WARN, STATUS_CRIT]
    sizes = [counts.get(l, 0) for l in labels]
    ax1.pie(sizes, labels=labels, colors=["#27ae60", "#f1c40f", "#e74c3c"],
            autopct="%1.1f%%", startangle=90, explode=(0.02, 0.05, 0.08))
    ax1.set_title("Status distribution")

    ax2 = fig.add_subplot(2, 2, 2)
    values = [latest["CH4"] / CRIT_CH4, latest["CO"] / CRIT_CO, latest["CO2"] / CRIT_CO2]
    warn_line = [WARN_CH4 / CRIT_CH4, WARN_CO / CRIT_CO, WARN_CO2 / CRIT_CO2]
    gases = ["CH4", "CO", "CO2"]
    bar_colors = [
        "#e74c3c" if v >= 1 else "#f1c40f" if v >= w else "#27ae60"
        for v, w in zip(values, warn_line)
    ]
    ax2.bar(gases, values, color=bar_colors, width=0.55)
    ax2.axhline(1.0, color="#c0392b", linestyle="--", label="Critical")
    ax2.plot(gases, warn_line, "o--", color="#c9a227", label="Warning")
    ax2.set_ylim(0, max(1.2, max(values) * 1.15))
    ax2.set_title("Latest reading vs thresholds")
    ax2.legend(fontsize=8)

    ax3 = fig.add_subplot(2, 1, 2)
    code_map = {STATUS_SAFE: 0, STATUS_WARN: 1, STATUS_CRIT: 2}
    status_code = df_in["Status"].map(code_map)
    ax3.fill_between(df_in["Timestamp"], status_code, step="mid", alpha=0.35)
    ax3.plot(df_in["Timestamp"], status_code, drawstyle="steps-mid", color="#2c3e50")
    ax3.set_yticks([0, 1, 2])
    ax3.set_yticklabels([STATUS_SAFE, STATUS_WARN, STATUS_CRIT])
    ax3.set_title("Status timeline")
    ax3.set_xlabel("Time")
    plt.tight_layout()
    plt.show()


render_cmu_dashboard(data, alert_feed)

# Save results (same idea as your original script)
data.to_csv("mining_gas_results.csv", index=False)
alert_feed.to_csv("mining_gas_alerts.csv", index=False)
print("\nResults saved as mining_gas_results.csv")
print("Software Proof of Concept Completed!")
'''
)

md(
    r"""
## Step 7 — Add YOUR test data (optional)

Put your CSV here to check the code.

**Required columns:** `Timestamp`, `CH4`, `CO`, `CO2`  
(or `timestamp`, `ch4_pct`, `co_ppm`, `co2_ppm` — both work)
"""
)

code(
    r'''
# =============================================================================
# TEST DATA SLOT
# =============================================================================

def load_test_csv(path: str) -> pd.DataFrame:
    raw = pd.read_csv(path)
    # Accept either naming style
    rename = {
        "timestamp": "Timestamp",
        "ch4_pct": "CH4",
        "co_ppm": "CO",
        "co2_ppm": "CO2",
    }
    raw = raw.rename(columns={k: v for k, v in rename.items() if k in raw.columns})
    required = {"Timestamp", "CH4", "CO", "CO2"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    raw["Timestamp"] = pd.to_datetime(raw["Timestamp"])
    return raw.sort_values("Timestamp").reset_index(drop=True)


# Starter template (download from Colab files panel, edit, re-upload)
template = pd.DataFrame({
    "Timestamp": pd.date_range("2026-01-01 08:00:00", periods=12, freq="30min"),
    "CH4": [0.10, 0.12, 0.15, 0.40, 0.70, 1.10, 0.80, 0.30, 0.12, 0.11, 0.10, 0.09],
    "CO":  [8, 9, 10, 18, 30, 55, 40, 20, 10, 9, 8, 8],
    "CO2": [800, 820, 900, 1500, 4000, 9000, 6000, 2000, 900, 850, 820, 800],
})
TEMPLATE_PATH = "my_helmet_test_template.csv"
template.to_csv(TEMPLATE_PATH, index=False)
print("Template saved:", TEMPLATE_PATH)
print(template.to_string(index=False))

# In Colab, uncomment to upload from your laptop:
# from google.colab import files
# uploaded = files.upload()
# YOUR_CSV_PATH = list(uploaded.keys())[0]

USE_YOUR_DATA = False                 # <-- set True to test your CSV
YOUR_CSV_PATH = TEMPLATE_PATH         # <-- your filename after upload

if USE_YOUR_DATA:
    test = load_test_csv(YOUR_CSV_PATH)
    X_t = scaler.transform(test[FEATURE_COLS])
    test["Prediction"] = model.predict(X_t)
    test["anomaly_score"] = np.round(-model.decision_function(X_t), 4)
    test["Status"] = test.apply(classify, axis=1)
    test["alert_reason"] = test.apply(explain, axis=1)
    test_alerts = build_alert_feed(test)

    print("\nStatus on YOUR data:")
    print(test["Status"].value_counts().to_string())
    render_cmu_dashboard(test, test_alerts)
    test.to_csv("mining_gas_results_YOUR_DATA.csv", index=False)
    print("Saved: mining_gas_results_YOUR_DATA.csv")
else:
    print("\nUSE_YOUR_DATA=False — using built-in simulated data.")
    print("To test your file: set USE_YOUR_DATA=True, set YOUR_CSV_PATH, re-run this cell.")
'''
)

md(r"""## Step 8 — Investor pitch summary""")

code(
    r'''
counts = data["Status"].value_counts()
print("=" * 72)
print("INVESTOR PITCH SUMMARY — AI Mining Safety Helmet PoC")
print("=" * 72)
print(
    f"\nProved (software-only):\n"
    f"  • {len(data):,} CH4/CO/CO2 readings (simulated smart helmet)\n"
    f"  • Isolation Forest multi-gas anomaly detection\n"
    f"  • Live triage: "
    f"{STATUS_SAFE} {counts.get(STATUS_SAFE, 0)} | "
    f"{STATUS_WARN} {counts.get(STATUS_WARN, 0)} | "
    f"{STATUS_CRIT} {counts.get(STATUS_CRIT, 0)}\n"
)
print("Hazards caught in this demo:")
if alert_feed.empty:
    print("  (none)")
else:
    for i, (_, row) in enumerate(alert_feed.iterrows(), 1):
        print(f"  {i}. {row['Status']} @ {row['Timestamp']} — {row['alert_reason']}")
print(
    "\nNext steps (outside this PoC):\n"
    "  1) Connect real CH4/CO/CO2 sensors on the helmet\n"
    "  2) ESP32 / wireless stream into this CMU classifier\n"
    "  3) Pilot with one mine section\n"
)
print("=" * 72)
print("Demo status: READY FOR PITCH  |  Hardware required: NONE")
print("=" * 72)
'''
)

md(
    r"""
---
*Software-only PoC · Google Colab · Future: helmet sensors + ESP32 + wireless CMU*
"""
)

nb.cells = cells
out = "/workspace/notebooks/AI_Coal_Mine_Safety_PoC.ipynb"
with open(out, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print(f"Wrote {out} ({len(nb.cells)} cells)")
