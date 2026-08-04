# AI Coal Mine Safety System — Software PoC

Software-only Proof of Concept for **AI-powered early hazard detection** in coal mines, using three gases:

- **CH₄** (Methane)
- **CO** (Carbon Monoxide)
- **CO₂** (Carbon Dioxide)

Built for a startup investor pitch. Runs in **Google Colab** with no hardware, sensors, IoT, or cloud services.

## Quick start (Google Colab)

**Open this link (PR branch):**  
https://colab.research.google.com/github/isr808/Thewakas/blob/cursor/coal-mine-safety-poc-c431/notebooks/AI_Coal_Mine_Safety_PoC.ipynb

1. **Runtime → Run all**
2. Wait until graphs + CMU dashboard appear
3. **Hide code** so investors only see outputs: use Colab **View → Show/hide code** (or collapse code cells)
4. Present in this order: gas charts → anomaly score → alert feed → CMU dashboard → final pitch summary

Seeing code + graphs together is normal. After you hide code, the notebook becomes a clean demo screen.

## What “correct” looks like

| Check | Expected |
|-------|----------|
| Readings | ~1,200 samples over one simulated shift |
| Status mix | Mostly 🟢 Safe, some 🟡 Warning, a few 🔴 Critical |
| Alerts | About **3** sustained Critical events (methane, CO, poor ventilation) |
| Dashboard | Pie chart + gauges + status timeline at the bottom |
| Pitch summary | Final cell prints `Demo status: READY FOR PITCH` |

## What the PoC demonstrates

| Step | Outcome |
|------|---------|
| Simulated smart-helmet feed | 1,200+ time-series readings (mostly normal + gradual hazards) |
| Isolation Forest (scikit-learn) | Learns normal multi-gas behaviour and scores anomalies |
| Alert fusion | Each reading classified as Safe / Warning / Critical |
| CMU dashboard | Operator-style view with status mix, gauges, and timeline |
| Real-data hook | Same pipeline can later load helmet CSV instead of the simulator |

## Add your own test data

In the notebook, go to **Step 9 — Where to add YOUR test data**:

1. Use the generated template CSV (`my_helmet_test_template.csv`) or upload your own
2. Required columns: `timestamp`, `ch4_pct`, `co_ppm`, `co2_ppm`
3. Set `USE_YOUR_DATA = True` and `YOUR_CSV_PATH = "your_file.csv"`
4. Re-run that cell to score your data with the same AI + CMU pipeline

A starter file is also in the repo: `data/sample_helmet_test.csv`

## Project layout

```
notebooks/AI_Coal_Mine_Safety_PoC.ipynb   # Main Colab demo (start here)
data/sample_helmet_test.csv              # Example CSV for testing your own values
scripts/build_notebook.py                # Regenerates the notebook if needed
requirements.txt                         # Local/runtime dependencies
```

## Local run (optional)

```bash
pip install -r requirements.txt
jupyter notebook notebooks/AI_Coal_Mine_Safety_PoC.ipynb
```

## Design notes

- **Clarity over complexity** — modular functions, beginner-friendly comments, explainable alerts
- **Scalable path** — swap `generate_simulated_sensor_data()` for `load_real_sensor_data()` when the smart helmet is ready
- **Out of scope** — firmware, BLE/IoT transport, and cloud hosting (intentionally deferred)
