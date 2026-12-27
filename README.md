<div align="center">
  <h1>Magnesium pharmacokinetics simulator</h1>
  <p><i>What happens to blood magnesium after a dose, and for whom?</i></p>

[![CI](https://github.com/BinaryWiz4rd/magnesium-pharmacokinetics/actions/workflows/ci.yml/badge.svg)](https://github.com/BinaryWiz4rd/magnesium-pharmacokinetics/actions/workflows/ci.yml)
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/BinaryWiz4rd/magnesium-pharmacokinetics)
[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)](https://streamlit.io/)
[![PK Modeling](https://img.shields.io/badge/PK-Modeling-green)](#)
[![Monte Carlo](https://img.shields.io/badge/Monte%20Carlo-Population%20Simulation-orange)](#)
</div>

Give a dose, see the curve. Or name the target range and get the dose. An interactive simulator built on one- and two-compartment pharmacokinetics, with literature-based parameters and an endogenous magnesium baseline.

<p align="center">
  <img src="docs/images/app/tour.gif" width="850" alt="Tour of the dashboard: Home, one compartment, repeated dosing, dose planner, renal wasting, Monte Carlo">
</p>

## What you can do

- **Compare routes**: IV bolus, IV infusion, oral citrate, oral oxide, in a 1- or 2-compartment model.
- **Repeat doses**: watch magnesium accumulate to a steady state, with peak and trough.
- **Plan a dose**: the inverse question, solved exactly. Which dose or infusion rate keeps the level in the window?
- **Change the kidneys**: an eGFR input slows clearance on every healthy-adult page.
- **Compare diseases**: Gitelman, Bartter 4, EAST/SeSAME and CNNM2 wasting against a healthy person.
- **Compare people**: Monte Carlo over hundreds of virtual adults.

The dashboard menu is grouped by who is simulated (**Healthy adult**, **Kidney disease**, **Population**), and the Home page explains magnesium and where to start.

## Quick start

Needs Python 3.10+. Run from the repository root.

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py             # opens http://localhost:8501
```

```bash
python -m mg_pk_model.interfaces.cli                 # metrics + pk_simulation_plot.png
python -m pip install pytest
python -m pytest -m "not browser"   # tests
```

The browser smoke test clicks through every menu entry in real Chromium (`pip install playwright && playwright install chromium`, then `python -m pytest -m browser`). CI runs the tests on Python 3.10-3.12, on the oldest and newest Streamlit/Plotly, and the browser test, weekly as well as on every push. `python scripts/make_preview.py` regenerates the GIF above.

If a module is missing, the environment is not active; if `mg_pk_model` is missing, you are not in the repository root.

**No Python setup?** Click the Codespaces badge above for a browser preview, or use Docker:

```bash
docker build -t mg-pk . && docker run --rm -p 8501:8501 mg-pk
```

## How the planner works

The models are linear in dose, so concentration = baseline + dose × response to 1 mg. Staying inside the window then needs `dose ≥ (low − baseline) / min(response)` and `dose ≤ (high − baseline) / max(response)`: an exact range, no search. eGFR scales clearance by `1 − 0.9 (1 − eGFR/100)`; that 90% renal share is a modelling assumption (`domain/kidney.py`).

## Docs

- [Project report (PDF)](docs/Mg_PK_LabReport.pdf): the equations, parameters and the genetic kidney disorders behind the baselines.
- [Architecture](docs/ARCHITECTURE.md): domain → application → interfaces, and how to extend it.
- [UI design](docs/UI_DESIGN.md): navigation and what each colour means.

## Defaults

70 kg, half-life 30 h at eGFR 100, baseline 0.85 mmol/L, target window 0.85–1.10 mmol/L (a project assumption, not a clinical standard), citrate bioavailability 0.31, oxide 0.055.

## Disclaimer

For education, modelling and research only. Not for clinical decisions, treatment or medical advice.