#!/usr/bin/env python3
"""Generate the AI Coal Mine Safety PoC Colab notebook."""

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
# AI Coal Mine Safety System — Software PoC
### Early Hazard Detection with CH₄ · CO · CO₂ | Investor Demo (Google Colab)

**Goal:** Demonstrate how AI can spot *gradually developing* multi-gas hazards **before** they become emergencies — using only three gases and no hardware.

| Layer | What this notebook shows |
|-------|--------------------------|
| **Data** | 1,200+ simulated smart-helmet readings (mostly normal + a few slow-build hazard events) |
| **AI** | Scikit-learn **Isolation Forest** learns “normal” multi-gas behaviour and flags anomalies |
| **Alerts** | Each reading → 🟢 Safe / 🟡 Warning / 🔴 Critical |
| **CMU** | A simple Central Monitoring Unit dashboard for operators |

> **Future path:** Swap the simulator for real smart-helmet sensor CSV/stream. The AI + CMU layers stay the same.
"""
)

md(
    r"""
## Pitch mode (show this to investors)

Seeing lots of code is normal in Colab. For a clean pitch screen, hide the code and only show outputs:

1. Open this notebook in Colab
2. **Runtime → Run all** (wait until the CMU dashboard appears at the bottom)
3. Hide code: click the **three dots** under **View** / use **View → Show/hide code**  
   (or collapse each code cell with the arrow next to it)
4. Scroll and present **only** these outputs, in this order:

| Order | What to show | What to say |
|------:|--------------|-------------|
| 1 | **Gas timeline charts** (3 panels) | “Simulated smart-helmet feed. Most of the shift is normal. Watch three hazards build gradually.” |
| 2 | **Yellow / red dots on the charts** | “AI + safety rules mark Warning and Critical as gases rise — early detection, not just a late alarm.” |
| 3 | **Anomaly score chart** | “Isolation Forest scores unusual *combinations* of CH₄, CO, and CO₂ — multi-gas intelligence.” |
| 4 | **Alert feed** | “Operator messages with plain-language reasons — what the dispatcher would see.” |
| 5 | **CMU dashboard** (last big figure) | “Central Monitoring Unit view: status mix, live gauges, and a full-shift timeline.” |
| 6 | **Final pitch summary cell** | One-screen wrap-up for investors (auto-generated after Run all). |

**Success check:** you should see ~1,200 readings, mostly 🟢 Safe, some 🟡 Warning, a few 🔴 Critical events (methane, CO, ventilation).
"""
)

md(
    r"""
## How to run (Google Colab)

1. Open this notebook in [Google Colab](https://colab.research.google.com/)
2. **Runtime → Run all**
3. Hide code (see Pitch mode above), then scroll to the plots, alerts, and CMU dashboard

No sensors, IoT gateways, or cloud accounts required.
"""
)

md(
    r"""
## Step 0 — Install & import libraries

Colab already includes most packages; we pin a quick install for reproducibility.
"""
)

code(
    r"""
# Works in Google Colab and locally
%pip install -q pandas numpy matplotlib scikit-learn

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from datetime import datetime, timedelta

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Nice, readable plots
plt.rcParams.update({
    "figure.figsize": (14, 4),
    "axes.grid": True,
    "grid.alpha": 0.25,
    "font.size": 11,
})

print("Libraries ready")
"""
)

md(
    r"""
## Step 1 — Configuration (safety thresholds & simulation knobs)

These thresholds are **illustrative** for a PoC (inspired by common underground monitoring practice). Tune them for your jurisdiction / mine standards later.

| Gas | Unit | Warning | Critical | Why it matters |
|-----|------|---------|----------|----------------|
| **CH₄** Methane | % vol | ≥ 0.50 | ≥ 1.00 | Explosion / fire risk |
| **CO** Carbon Monoxide | ppm | ≥ 25 | ≥ 50 | Toxic, incomplete combustion |
| **CO₂** Carbon Dioxide | ppm | ≥ 5,000 | ≥ 10,000 | Asphyxiation / poor ventilation |
"""
)

code(
    r"""
# ---------------------------------------------------------------------------
# CONFIG — change these without touching the AI logic
# ---------------------------------------------------------------------------
CONFIG = {
    # Simulation
    "n_samples": 1200,              # 1000+ readings
    "sample_interval_sec": 30,      # one reading every 30 seconds
    "random_seed": 42,              # reproducible demo for investor pitch
    "miner_id": "HELMET-A07",
    "zone": "Longwall Face · Section B",

    # Normal ambient baselines (healthy mine atmosphere)
    "ch4_mean_pct": 0.12,
    "ch4_std_pct": 0.04,
    "co_mean_ppm": 8.0,
    "co_std_ppm": 3.0,
    "co2_mean_ppm": 800.0,
    "co2_std_ppm": 120.0,

    # Rule-based safety thresholds (illustrative)
    "warn_ch4": 0.50,
    "crit_ch4": 1.00,
    "warn_co": 25.0,
    "crit_co": 50.0,
    "warn_co2": 5000.0,
    "crit_co2": 10000.0,

    # Isolation Forest
    "contamination": 0.04,          # expect ~4% anomalies in training window
    "n_estimators": 200,
}

# Status labels used everywhere (CMU + plots + alerts)
STATUS_SAFE = "\U0001F7E2 Safe"
STATUS_WARN = "\U0001F7E1 Warning"
STATUS_CRIT = "\U0001F534 Critical"

print("CONFIG loaded")
for k, v in CONFIG.items():
    print(f"  {k}: {v}")
"""
)

md(
    r"""
## Step 2 — Generate simulated smart-helmet time-series

We create **mostly normal** readings, then inject a few **gradual** hazard patterns (not sudden spikes) so the AI can demonstrate *early* detection:

1. **Methane seep** — CH₄ rises slowly (ventilation / seam gas)
2. **Combustion signature** — CO rises with a mild CO₂ lift (early fire / exhaust)
3. **Poor ventilation** — CO₂ climbs while CH₄ drifts up (airflow failure)

> **Replace later:** keep the same column names (`timestamp`, `ch4_pct`, `co_ppm`, `co2_ppm`) when plugging in real helmet data.
"""
)

code(
    r'''
def generate_simulated_sensor_data(cfg: dict) -> pd.DataFrame:
    """
    Build a realistic hypothetical gas time-series for the PoC.

    Returns a DataFrame with columns matching a future smart-helmet feed:
      timestamp, miner_id, zone, ch4_pct, co_ppm, co2_ppm
    """
    rng = np.random.default_rng(cfg["random_seed"])
    n = cfg["n_samples"]

    start = datetime(2026, 8, 4, 8, 0, 0)
    timestamps = [
        start + timedelta(seconds=i * cfg["sample_interval_sec"]) for i in range(n)
    ]

    # --- Baseline "healthy mine" noise ------------------------------------
    ch4 = rng.normal(cfg["ch4_mean_pct"], cfg["ch4_std_pct"], n)
    co = rng.normal(cfg["co_mean_ppm"], cfg["co_std_ppm"], n)
    co2 = rng.normal(cfg["co2_mean_ppm"], cfg["co2_std_ppm"], n)

    # Soft activity drift (subtle, still normal)
    t = np.arange(n)
    ch4 += 0.01 * np.sin(2 * np.pi * t / 240)
    co += 1.5 * np.sin(2 * np.pi * t / 180)
    co2 += 40 * np.sin(2 * np.pi * t / 300)

    # Clamp to physically sensible floors
    ch4 = np.clip(ch4, 0.01, None)
    co = np.clip(co, 0.5, None)
    co2 = np.clip(co2, 400, None)

    # --- Hazard event helpers (gradual ramps) -----------------------------
    def apply_ramp(series, start_i, length, peak):
        """Linear rise then linear fall — mimics a developing condition."""
        end = min(n, start_i + length)
        half = (end - start_i) // 2
        if half < 2:
            return series
        up = np.linspace(0, peak, half)
        down = np.linspace(peak, 0, end - start_i - half)
        profile = np.concatenate([up, down])
        series = series.copy()
        series[start_i:end] = series[start_i:end] + profile
        return series

    # Event 1: Methane seep (~ index 280-420)
    ch4 = apply_ramp(ch4, 280, 140, peak=0.95)

    # Event 2: Combustion / CO rise with mild CO2 (~ index 620-760)
    co = apply_ramp(co, 620, 140, peak=55)
    co2 = apply_ramp(co2, 620, 140, peak=55 * 40)

    # Event 3: Poor ventilation — CO2 + slow CH4 (~ index 900-1050)
    co2 = apply_ramp(co2, 900, 150, peak=9500)
    ch4 = apply_ramp(ch4, 900, 150, peak=0.55)

    df = pd.DataFrame({
        "timestamp": timestamps,
        "miner_id": cfg["miner_id"],
        "zone": cfg["zone"],
        "ch4_pct": np.round(ch4, 3),
        "co_ppm": np.round(co, 1),
        "co2_ppm": np.round(co2, 0),
    })
    return df


# Generate dataset
df = generate_simulated_sensor_data(CONFIG)
print(f"Generated {len(df):,} readings")
print(f"Time span: {df['timestamp'].iloc[0]} -> {df['timestamp'].iloc[-1]}")
print(f"Miner / zone: {CONFIG['miner_id']} @ {CONFIG['zone']}")
try:
    display(df.head(8))
except NameError:
    print(df.head(8).to_string(index=False))
'''
)

md(
    r"""
## Step 3 — Quick data health check

Before training, confirm ranges look sensible. In production this would be your sensor QA step.
"""
)

code(
    r"""
print("=== Dataset summary ===")
summary = df[["ch4_pct", "co_ppm", "co2_ppm"]].describe().round(2)
try:
    display(summary)  # Colab / Jupyter
except NameError:
    print(summary)

print("\nColumn schema (ready for real helmet CSV later):")
print(df.dtypes)
"""
)

md(
    r"""
## Step 4 — Train Isolation Forest on multi-gas behaviour

**Isolation Forest** is a lightweight unsupervised model: it learns what “normal” combinations of CH₄ / CO / CO₂ look like, then scores how *unusual* each new reading is.

Why it fits this PoC:
- Needs **no labelled accidents** (important for early-stage mines data)
- Catches **multi-gas** oddities that single-threshold rules can miss
- Fast enough for edge / helmet / CMU deployment later

We also keep simple **rule thresholds** and fuse both signals for Safe / Warning / Critical.
"""
)

code(
    r'''
FEATURE_COLS = ["ch4_pct", "co_ppm", "co2_ppm"]


def train_anomaly_model(data: pd.DataFrame, cfg: dict):
    """
    Scale features and fit Isolation Forest.

    Returns: (scaler, model, feature_matrix)
    """
    X = data[FEATURE_COLS].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = IsolationForest(
        n_estimators=cfg["n_estimators"],
        contamination=cfg["contamination"],
        random_state=cfg["random_seed"],
        n_jobs=-1,
    )
    model.fit(X_scaled)
    return scaler, model, X_scaled


scaler, iso_forest, X_scaled = train_anomaly_model(df, CONFIG)

# decision_function: higher = more normal; lower = more anomalous
# Convert to an easy "anomaly score" where higher = more suspicious
raw_scores = iso_forest.decision_function(X_scaled)
anomaly_score = -raw_scores
iso_label = iso_forest.predict(X_scaled)  # 1 = inlier, -1 = outlier

df["anomaly_score"] = np.round(anomaly_score, 4)
df["iso_outlier"] = iso_label == -1

print("Isolation Forest trained")
print(f"Outliers flagged by model: {df['iso_outlier'].sum()} / {len(df)}")
print(
    f"Anomaly score range: {df['anomaly_score'].min():.3f} -> {df['anomaly_score'].max():.3f}"
)
'''
)

md(
    r"""
## Step 5 — Classify each reading: Safe · Warning · Critical

**Fusion logic (clear for investors):**

1. **Rule layer** — if any gas crosses Warning / Critical thresholds → escalate
2. **AI layer** — if Isolation Forest marks an outlier (unusual multi-gas pattern) → at least Warning
3. **Severity boost** — high anomaly score near thresholds → Critical

This keeps the system **explainable**: operators see *why* an alert fired.
"""
)

code(
    r'''
def rule_severity(row, cfg: dict) -> str:
    """Threshold-only severity for one reading."""
    if (
        row["ch4_pct"] >= cfg["crit_ch4"]
        or row["co_ppm"] >= cfg["crit_co"]
        or row["co2_ppm"] >= cfg["crit_co2"]
    ):
        return STATUS_CRIT
    if (
        row["ch4_pct"] >= cfg["warn_ch4"]
        or row["co_ppm"] >= cfg["warn_co"]
        or row["co2_ppm"] >= cfg["warn_co2"]
    ):
        return STATUS_WARN
    return STATUS_SAFE


def classify_reading(row, cfg: dict, score_crit_cut: float) -> str:
    """Fuse rule thresholds + Isolation Forest into a single status."""
    rule = rule_severity(row, cfg)

    ai_suspicious = bool(row["iso_outlier"])
    ai_very_suspicious = row["anomaly_score"] >= score_crit_cut

    if rule == STATUS_CRIT or (ai_very_suspicious and rule == STATUS_WARN):
        return STATUS_CRIT
    if rule == STATUS_WARN or ai_suspicious:
        return STATUS_WARN
    return STATUS_SAFE


def explain_alert(row, cfg: dict) -> str:
    """Human-readable reason string for CMU / alerts panel."""
    reasons = []
    if row["ch4_pct"] >= cfg["crit_ch4"]:
        reasons.append(f"CH4 critical ({row['ch4_pct']:.2f}%)")
    elif row["ch4_pct"] >= cfg["warn_ch4"]:
        reasons.append(f"CH4 elevated ({row['ch4_pct']:.2f}%)")

    if row["co_ppm"] >= cfg["crit_co"]:
        reasons.append(f"CO critical ({row['co_ppm']:.0f} ppm)")
    elif row["co_ppm"] >= cfg["warn_co"]:
        reasons.append(f"CO elevated ({row['co_ppm']:.0f} ppm)")

    if row["co2_ppm"] >= cfg["crit_co2"]:
        reasons.append(f"CO2 critical ({row['co2_ppm']:.0f} ppm)")
    elif row["co2_ppm"] >= cfg["warn_co2"]:
        reasons.append(f"CO2 elevated ({row['co2_ppm']:.0f} ppm)")

    if row["iso_outlier"] and not reasons:
        reasons.append("Unusual multi-gas pattern (AI)")
    elif row["iso_outlier"]:
        reasons.append("AI confirms abnormal pattern")

    return "; ".join(reasons) if reasons else "Normal operating range"


# Critical cut = 75th percentile of anomaly scores among model outliers
outlier_scores = df.loc[df["iso_outlier"], "anomaly_score"]
if len(outlier_scores):
    SCORE_CRIT_CUT = float(outlier_scores.quantile(0.75))
else:
    SCORE_CRIT_CUT = float(df["anomaly_score"].quantile(0.98))

df["status"] = df.apply(
    lambda r: classify_reading(r, CONFIG, SCORE_CRIT_CUT), axis=1
)
df["alert_reason"] = df.apply(lambda r: explain_alert(r, CONFIG), axis=1)

status_counts = df["status"].value_counts()
print("Classification complete\n")
print(status_counts.to_string())
print(f"\nAI critical-score cut (75th pct of outliers): {SCORE_CRIT_CUT:.4f}")
'''
)

md(
    r"""
## Step 6 — Visualize gases over time + highlight anomalies

Three panels (one per gas) with Warning / Critical threshold lines. Anomalous points are marked so investors can *see* early detection during the gradual ramps.
"""
)

code(
    r'''
def plot_gas_timeseries(data: pd.DataFrame, cfg: dict):
    """Plot CH4 / CO / CO2 with thresholds and anomaly markers."""
    fig, axes = plt.subplots(3, 1, figsize=(15, 10), sharex=True)
    fig.suptitle(
        f"Smart Helmet Gas Timeline — {cfg['miner_id']} | {cfg['zone']}",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    specs = [
        ("ch4_pct", "CH4 Methane (% vol)", cfg["warn_ch4"], cfg["crit_ch4"], "#1f77b4"),
        ("co_ppm", "CO Carbon Monoxide (ppm)", cfg["warn_co"], cfg["crit_co"], "#ff7f0e"),
        ("co2_ppm", "CO2 Carbon Dioxide (ppm)", cfg["warn_co2"], cfg["crit_co2"], "#2ca02c"),
    ]

    warn_mask = data["status"] == STATUS_WARN
    crit_mask = data["status"] == STATUS_CRIT

    for ax, (col, title, warn, crit, color) in zip(axes, specs):
        ax.plot(
            data["timestamp"], data[col],
            color=color, linewidth=1.1, alpha=0.85, label=title,
        )
        ax.axhline(warn, color="#c9a227", linestyle="--", linewidth=1.2, label=f"Warning >= {warn}")
        ax.axhline(crit, color="#c0392b", linestyle="--", linewidth=1.2, label=f"Critical >= {crit}")

        ax.scatter(
            data.loc[warn_mask, "timestamp"],
            data.loc[warn_mask, col],
            c="#f1c40f", s=18, zorder=5, label=STATUS_WARN,
        )
        ax.scatter(
            data.loc[crit_mask, "timestamp"],
            data.loc[crit_mask, col],
            c="#e74c3c", s=28, zorder=6, label=STATUS_CRIT,
        )
        ax.set_ylabel(title.split("(")[0].strip())
        ax.legend(loc="upper left", fontsize=8, ncol=2)

    axes[-1].set_xlabel("Time")
    plt.tight_layout()
    plt.show()


def plot_anomaly_score(data: pd.DataFrame):
    """Show Isolation Forest anomaly score over time."""
    fig, ax = plt.subplots(figsize=(15, 3.5))
    color_map = {
        STATUS_SAFE: "#27ae60",
        STATUS_WARN: "#f1c40f",
        STATUS_CRIT: "#e74c3c",
    }
    colors = data["status"].map(color_map)
    ax.scatter(data["timestamp"], data["anomaly_score"], c=colors, s=10, alpha=0.8)
    ax.set_title("AI Anomaly Score Over Time (higher = more unusual multi-gas behaviour)")
    ax.set_ylabel("Anomaly score")
    ax.set_xlabel("Time")
    legend = [
        Patch(color="#27ae60", label=STATUS_SAFE),
        Patch(color="#f1c40f", label=STATUS_WARN),
        Patch(color="#e74c3c", label=STATUS_CRIT),
    ]
    ax.legend(handles=legend, loc="upper left")
    plt.tight_layout()
    plt.show()


plot_gas_timeseries(df, CONFIG)
plot_anomaly_score(df)
'''
)

md(
    r"""
## Step 7 — Alert messages (operator feed)

A chronological list of Warning / Critical events — what a CMU dispatcher would see.

Status key: **Safe** (green) · **Warning** (yellow) · **Critical** (red)
"""
)

code(
    r'''
def build_alert_feed(
    data: pd.DataFrame,
    limit: int = 15,
    min_window_samples: int = 5,
) -> pd.DataFrame:
    """
    Collapse each contiguous non-safe window into ONE alert row.
    Tiny threshold flickers are dropped so the investor feed stays clear.
    """
    work = data.copy()
    is_alert = work["status"] != STATUS_SAFE
    work["block"] = (is_alert != is_alert.shift(fill_value=False)).cumsum()

    alerts = work[is_alert]
    if alerts.empty:
        return alerts

    severity = {STATUS_SAFE: 0, STATUS_WARN: 1, STATUS_CRIT: 2}
    rows = []
    for _, block in alerts.groupby("block"):
        peak = block.sort_values("anomaly_score", ascending=False).iloc[0]
        worst_status = max(block["status"], key=lambda s: severity[s])
        # Keep sustained events, or any Critical spike
        if len(block) < min_window_samples and worst_status != STATUS_CRIT:
            continue
        rows.append({
            "timestamp": peak["timestamp"],
            "status": worst_status,
            "ch4_pct": peak["ch4_pct"],
            "co_ppm": peak["co_ppm"],
            "co2_ppm": peak["co2_ppm"],
            "anomaly_score": peak["anomaly_score"],
            "alert_reason": peak["alert_reason"],
            "window_start": block["timestamp"].iloc[0],
            "window_end": block["timestamp"].iloc[-1],
            "samples_in_window": len(block),
        })

    feed = pd.DataFrame(rows)
    if feed.empty:
        return feed
    return feed.sort_values("timestamp").tail(limit)


alert_feed = build_alert_feed(df, limit=15)

print("=" * 72)
print("ALERT FEED — Central Monitoring Unit")
print("=" * 72)
if alert_feed.empty:
    print("No alerts in this window.")
else:
    for _, row in alert_feed.iterrows():
        print(
            f"{row['timestamp']} | {row['status']}  "
            f"(window {row['window_start']} -> {row['window_end']}, "
            f"n={int(row['samples_in_window'])})\n"
            f"   CH4={row['ch4_pct']:.2f}%  CO={row['co_ppm']:.0f}ppm  "
            f"CO2={row['co2_ppm']:.0f}ppm  | score={row['anomaly_score']:.3f}\n"
            f"   -> {row['alert_reason']}\n"
        )

show_cols = [
    "timestamp", "status", "ch4_pct", "co_ppm", "co2_ppm",
    "anomaly_score", "alert_reason", "samples_in_window",
]
alert_table = alert_feed[show_cols].reset_index(drop=True)
try:
    display(alert_table)
except NameError:
    print(alert_table.to_string(index=False))
'''
)

md(
    r"""
## Step 8 — Central Monitoring Unit (CMU) Dashboard

A single-screen operator view: live status, gas gauges, alert mix, and latest reading.
"""
)

code(
    r'''
def render_cmu_dashboard(data: pd.DataFrame, cfg: dict, alerts: pd.DataFrame):
    """Simple CMU-style dashboard for the investor demo."""
    latest = data.iloc[-1]
    counts = data["status"].value_counts()
    n = len(data)

    # Overall mine status = worst status in the last ~10 minutes (20 samples @ 30s)
    recent = data.tail(20)
    if (recent["status"] == STATUS_CRIT).any():
        overall = STATUS_CRIT
    elif (recent["status"] == STATUS_WARN).any():
        overall = STATUS_WARN
    else:
        overall = STATUS_SAFE

    print("+" + "-" * 70 + "+")
    print("|  CENTRAL MONITORING UNIT (CMU)  ·  AI Coal Mine Safety PoC".ljust(71) + "|")
    print("+" + "-" * 70 + "+")
    print(f"|  Miner: {cfg['miner_id']:<12}  Zone: {cfg['zone']:<38}|")
    print(f"|  Overall (last ~10 min): {overall:<42}|")
    print(
        f"|  Latest reading: {latest['timestamp']}   "
        f"status={latest['status']:<16}|"
    )
    gas_line = (
        f"|  CH4={latest['ch4_pct']:.2f}%   CO={latest['co_ppm']:.0f} ppm   "
        f"CO2={latest['co2_ppm']:.0f} ppm"
    )
    print(gas_line.ljust(71) + "|")
    print("+" + "-" * 70 + "+")
    print(
        f"Session totals -> Safe: {counts.get(STATUS_SAFE, 0)} | "
        f"Warning: {counts.get(STATUS_WARN, 0)} | "
        f"Critical: {counts.get(STATUS_CRIT, 0)}  (n={n})"
    )

    # ---- Visual dashboard ----
    fig = plt.figure(figsize=(15, 8))
    fig.suptitle("CMU Dashboard — AI Early Hazard Detection", fontsize=15, fontweight="bold")

    # 1) Status mix pie
    ax1 = fig.add_subplot(2, 2, 1)
    labels = [STATUS_SAFE, STATUS_WARN, STATUS_CRIT]
    sizes = [counts.get(l, 0) for l in labels]
    colors = ["#27ae60", "#f1c40f", "#e74c3c"]
    explode = (0.02, 0.05, 0.08)
    ax1.pie(
        sizes, labels=labels, colors=colors, autopct="%1.1f%%",
        startangle=90, explode=explode, textprops={"fontsize": 9},
    )
    ax1.set_title("Status distribution (full shift window)")

    # 2) Latest gauges as bars vs thresholds
    ax2 = fig.add_subplot(2, 2, 2)
    gases = ["CH4\n(% warn=0.5)", "CO\n(ppm warn=25)", "CO2\n(ppm warn=5k)"]
    values = [
        latest["ch4_pct"] / cfg["crit_ch4"],
        latest["co_ppm"] / cfg["crit_co"],
        latest["co2_ppm"] / cfg["crit_co2"],
    ]
    warn_line = [
        cfg["warn_ch4"] / cfg["crit_ch4"],
        cfg["warn_co"] / cfg["crit_co"],
        cfg["warn_co2"] / cfg["crit_co2"],
    ]
    bar_colors = []
    for v, w in zip(values, warn_line):
        if v >= 1.0:
            bar_colors.append("#e74c3c")
        elif v >= w:
            bar_colors.append("#f1c40f")
        else:
            bar_colors.append("#27ae60")
    ax2.bar(gases, values, color=bar_colors, width=0.55)
    ax2.axhline(1.0, color="#c0392b", linestyle="--", label="Critical (=1.0 normalized)")
    ax2.plot(gases, warn_line, "o--", color="#c9a227", label="Warning level")
    ax2.set_ylim(0, max(1.2, max(values) * 1.15))
    ax2.set_ylabel("Level / Critical threshold")
    ax2.set_title("Latest reading vs safety thresholds")
    ax2.legend(fontsize=8)

    # 3) Timeline of status
    ax3 = fig.add_subplot(2, 1, 2)
    status_code = data["status"].map({STATUS_SAFE: 0, STATUS_WARN: 1, STATUS_CRIT: 2})
    ax3.fill_between(data["timestamp"], status_code, step="mid", alpha=0.35, color="#34495e")
    ax3.plot(data["timestamp"], status_code, drawstyle="steps-mid", color="#2c3e50", linewidth=1)
    ax3.set_yticks([0, 1, 2])
    ax3.set_yticklabels([STATUS_SAFE, STATUS_WARN, STATUS_CRIT])
    ax3.set_title("Status timeline — early detection during gradual hazard build-up")
    ax3.set_xlabel("Time")

    plt.tight_layout()
    plt.show()

    # Save artifacts for pitch deck screenshots
    data.to_csv("coal_mine_safety_poc_readings.csv", index=False)
    alerts.to_csv("coal_mine_safety_poc_alerts.csv", index=False)
    print("\nSaved: coal_mine_safety_poc_readings.csv, coal_mine_safety_poc_alerts.csv")


render_cmu_dashboard(df, CONFIG, alert_feed)
'''
)

md(
    r"""
## Step 9 — Where to add YOUR test data

This is the place to plug in real (or sample) smart-helmet readings.

### CSV format required

Save a file like `my_helmet_test.csv` with these columns:

| Column | Example | Meaning |
|--------|---------|---------|
| `timestamp` | `2026-08-04 08:00:00` | Reading time |
| `ch4_pct` | `0.15` | Methane (% vol) |
| `co_ppm` | `10` | Carbon monoxide (ppm) |
| `co2_ppm` | `900` | Carbon dioxide (ppm) |

Optional columns: `miner_id`, `zone`

### How to test in Colab

1. Run the next cell to create a **sample template CSV** (or upload your own)
2. Set `USE_YOUR_DATA = True` and point `YOUR_CSV_PATH` to your file
3. Run that cell — it reuses the same AI + alert + CMU pipeline
"""
)

code(
    r'''
# =============================================================================
# TEST DATA SLOT — edit this cell to check the code with your own readings
# =============================================================================

def load_real_sensor_data(path: str) -> pd.DataFrame:
    """Load helmet / CMU CSV. Required columns: timestamp, ch4_pct, co_ppm, co2_ppm."""
    real = pd.read_csv(path, parse_dates=["timestamp"])
    required = {"timestamp", "ch4_pct", "co_ppm", "co2_ppm"}
    missing = required - set(real.columns)
    if missing:
        raise ValueError(f"Missing columns for helmet feed: {missing}")
    if "miner_id" not in real.columns:
        real["miner_id"] = CONFIG["miner_id"]
    if "zone" not in real.columns:
        real["zone"] = CONFIG["zone"]
    return real.sort_values("timestamp").reset_index(drop=True)


def score_and_classify(data: pd.DataFrame, cfg: dict, scaler, model, score_crit_cut: float):
    """Reuse the trained model to score a new dataframe."""
    out = data.copy()
    X_scaled = scaler.transform(out[FEATURE_COLS].values)
    out["anomaly_score"] = np.round(-model.decision_function(X_scaled), 4)
    out["iso_outlier"] = model.predict(X_scaled) == -1
    out["status"] = out.apply(
        lambda r: classify_reading(r, cfg, score_crit_cut), axis=1
    )
    out["alert_reason"] = out.apply(lambda r: explain_alert(r, cfg), axis=1)
    return out


# --- 1) Create a starter template you can download / edit --------------------
template = pd.DataFrame({
    "timestamp": pd.date_range("2026-08-04 08:00:00", periods=12, freq="30min"),
    "ch4_pct":   [0.10, 0.12, 0.15, 0.40, 0.70, 1.10, 0.80, 0.30, 0.12, 0.11, 0.10, 0.09],
    "co_ppm":    [8, 9, 10, 18, 30, 55, 40, 20, 10, 9, 8, 8],
    "co2_ppm":   [800, 820, 900, 1500, 4000, 9000, 6000, 2000, 900, 850, 820, 800],
    "miner_id":  CONFIG["miner_id"],
    "zone":      CONFIG["zone"],
})
TEMPLATE_PATH = "my_helmet_test_template.csv"
template.to_csv(TEMPLATE_PATH, index=False)
print(f"Template saved in Colab as: {TEMPLATE_PATH}")
print("Download it from the Colab file browser (left sidebar), edit values, re-upload if needed.\n")
print(template.to_string(index=False))

# --- 2) OPTIONAL: upload your own CSV in Colab --------------------------------
# Uncomment these 3 lines in Google Colab to pick a file from your computer:
# from google.colab import files
# uploaded = files.upload()          # choose your CSV
# YOUR_CSV_PATH = list(uploaded.keys())[0]

# --- 3) Point to your test file and flip this switch --------------------------
USE_YOUR_DATA = False                 # <-- set True to test your CSV
YOUR_CSV_PATH = TEMPLATE_PATH         # <-- or "my_helmet_test.csv" after upload

if USE_YOUR_DATA:
    print("\nLoading YOUR test data from:", YOUR_CSV_PATH)
    df_test = load_real_sensor_data(YOUR_CSV_PATH)
    df_test = score_and_classify(df_test, CONFIG, scaler, iso_forest, SCORE_CRIT_CUT)
    test_alerts = build_alert_feed(df_test)

    print("\nStatus counts on your data:")
    print(df_test["status"].value_counts().to_string())
    print("\nAlert feed on your data:")
    if test_alerts.empty:
        print("  No sustained alerts.")
    else:
        display_cols = ["timestamp", "status", "ch4_pct", "co_ppm", "co2_ppm", "alert_reason"]
        try:
            display(test_alerts[display_cols].reset_index(drop=True))
        except NameError:
            print(test_alerts[display_cols].to_string(index=False))

    plot_gas_timeseries(df_test, CONFIG)
    render_cmu_dashboard(df_test, CONFIG, test_alerts)
else:
    print("\nUSE_YOUR_DATA is False — still using the built-in simulated dataset.")
    print("To test your own readings:")
    print("  1. Edit / upload a CSV with columns: timestamp, ch4_pct, co_ppm, co2_ppm")
    print("  2. Set USE_YOUR_DATA = True")
    print("  3. Set YOUR_CSV_PATH to your filename")
    print("  4. Re-run this cell")
'''
)

md(
    r"""
## Pitch summary (investor one-pager)

Run the cell below after **Run all**. This is the slide-style wrap-up you can leave on screen at the end of the demo.
"""
)

code(
    r'''
def print_pitch_summary(data: pd.DataFrame, alerts: pd.DataFrame, cfg: dict):
    """Investor-facing wrap-up — keep this on screen at the end of the pitch."""
    counts = data["status"].value_counts()
    n_safe = int(counts.get(STATUS_SAFE, 0))
    n_warn = int(counts.get(STATUS_WARN, 0))
    n_crit = int(counts.get(STATUS_CRIT, 0))

    print("=" * 72)
    print("INVESTOR PITCH SUMMARY — AI Coal Mine Safety PoC")
    print("=" * 72)
    print(
        f"\nWhat we proved today (software-only):\n"
        f"  • Smart-helmet style feed: {len(data):,} readings of CH4 + CO + CO2\n"
        f"  • AI model: Isolation Forest learns normal multi-gas behaviour\n"
        f"  • Live triage: {STATUS_SAFE} {n_safe} | {STATUS_WARN} {n_warn} | {STATUS_CRIT} {n_crit}\n"
    )
    print("Hazards the system caught in this demo shift:")
    if alerts is None or alerts.empty:
        print("  (no sustained alerts)")
    else:
        for i, (_, row) in enumerate(alerts.iterrows(), start=1):
            print(f"  {i}. {row['status']} @ {row['timestamp']}")
            print(f"     {row['alert_reason']}")
    print(
        "\nWhy this matters:\n"
        "  • Early detection on GRADUAL build-ups (not only sudden spikes)\n"
        "  • Explainable alerts for the Central Monitoring Unit (CMU)\n"
        "  • Same pipeline later swaps simulator -> real smart-helmet sensors\n"
    )
    print(
        "Next product steps (outside this PoC):\n"
        "  1) Connect real CH4/CO/CO2 sensors on the helmet\n"
        "  2) Stream readings into this CMU classifier\n"
        "  3) Pilot with one mine section / one shift crew\n"
    )
    print("=" * 72)
    print("Demo status: READY FOR PITCH  |  Hardware required: NONE")
    print("=" * 72)


print_pitch_summary(df, alert_feed, CONFIG)
'''
)

md(
    r"""
## Summary for investors

| Capability | PoC evidence |
|------------|--------------|
| **Early hazard detection** | Gradual CH₄ / CO / CO₂ events flagged as Warning before full Critical |
| **Multi-gas AI** | Isolation Forest scores *combinations*, not just single sensors |
| **Operator clarity** | Safe / Warning / Critical + plain-language alert reasons |
| **CMU ready** | Dashboard + exportable CSV for the monitoring room |
| **Scalable path** | Same code path works when simulated data → real smart-helmet feed |

**Out of scope (intentionally):** hardware, BLE/IoT transport, cloud hosting — this is a **software-only** safety-intelligence proof.
"""
)

md(
    r"""
---
*Software-only PoC · No hardware required · Designed for Google Colab*
"""
)

nb.cells = cells

out = "/workspace/notebooks/AI_Coal_Mine_Safety_PoC.ipynb"
with open(out, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print(f"Wrote {out} ({len(nb.cells)} cells)")
