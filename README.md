# AI Coal Mine Safety System — Software PoC

Software-only Proof of Concept for **AI-powered early hazard detection** in coal mines, using three gases:

- **CH₄** (Methane)
- **CO** (Carbon Monoxide)
- **CO₂** (Carbon Dioxide)

Built for a startup investor pitch. Runs in **Google Colab** with no hardware, sensors, IoT, or cloud services.

## Quick start (Google Colab)

1. Open [`notebooks/AI_Coal_Mine_Safety_PoC.ipynb`](notebooks/AI_Coal_Mine_Safety_PoC.ipynb) in [Google Colab](https://colab.research.google.com/)
2. **Runtime → Run all**
3. Review the gas charts, alert feed, and Central Monitoring Unit (CMU) dashboard

## What the PoC demonstrates

| Step | Outcome |
|------|---------|
| Simulated smart-helmet feed | 1,200+ time-series readings (mostly normal + gradual hazards) |
| Isolation Forest (scikit-learn) | Learns normal multi-gas behaviour and scores anomalies |
| Alert fusion | Each reading classified as Safe / Warning / Critical |
| CMU dashboard | Operator-style view with status mix, gauges, and timeline |
| Real-data hook | Same pipeline can later load helmet CSV instead of the simulator |

## Project layout

```
notebooks/AI_Coal_Mine_Safety_PoC.ipynb   # Main Colab demo (start here)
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
