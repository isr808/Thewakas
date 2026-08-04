# AI Coal Mine Safety System — Software PoC

Software-only Proof of Concept for **AI-powered early hazard detection** in coal mines, using three gases:

- **CH₄** (Methane)
- **CO** (Carbon Monoxide)
- **CO₂** (Carbon Dioxide)

Built for a startup investor pitch. Runs in **Google Colab** with no hardware, sensors, IoT, or cloud services.

## Quick start (Google Colab)

**Open this link:**  
https://colab.research.google.com/github/isr808/Thewakas/blob/cursor/coal-mine-safety-poc-c431/notebooks/AI_Coal_Mine_Safety_PoC.ipynb

1. **Runtime → Run all**
2. Wait until graphs + CMU dashboard appear
3. **Hide code**: **View → Show/hide code**
4. Present: gas charts → alerts → CMU dashboard → pitch summary

### One-cell version (optional)

You can also paste / run `scripts/ai_mining_safety_poc_colab.py` as a single Colab cell (same core logic as your script).

## Add your own test data

In the notebook **Step 7**:

1. Use `my_helmet_test_template.csv` or upload your CSV
2. Columns: `Timestamp`, `CH4`, `CO`, `CO2`
3. Set `USE_YOUR_DATA = True` and re-run that cell

Starter file: `data/sample_helmet_test.csv`

## What “correct” looks like

| Check | Expected |
|-------|----------|
| Readings | ~1,200 samples |
| Status mix | Mostly 🟢 Safe, some 🟡 Warning, a few 🔴 Critical |
| Alerts | Sustained Critical events (methane, CO, ventilation) |
| Files written | `mining_gas_data.csv`, `mining_gas_results.csv` |
| Pitch summary | `Demo status: READY FOR PITCH` |

## Project layout

```
notebooks/AI_Coal_Mine_Safety_PoC.ipynb   # Main Colab demo
scripts/ai_mining_safety_poc_colab.py    # Single-script Colab version (your style)
data/sample_helmet_test.csv              # Example CSV for testing
scripts/build_notebook.py                # Regenerates the notebook
requirements.txt
```
