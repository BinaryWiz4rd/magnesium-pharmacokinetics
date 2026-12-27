<div align="center">
  <h1>Magnesium pharmacokinetics simulator</h1>
  <p><i>What happens to blood magnesium after a dose, and for whom?</i></p>

[![CI](https://img.shields.io/github/actions/workflow/status/BinaryWiz4rd/magnesium-pharmacokinetics/ci.yml?branch=main&style=flat-square&label=CI&labelColor=3a3a3a)](https://github.com/BinaryWiz4rd/magnesium-pharmacokinetics/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%E2%80%933.12-0072B2?style=flat-square&logo=python&logoColor=white&labelColor=3a3a3a)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-%E2%89%A51.36-D55E00?style=flat-square&logo=streamlit&logoColor=white&labelColor=3a3a3a)](https://streamlit.io/)
[![Docker](https://img.shields.io/badge/Docker-ready-009E73?style=flat-square&logo=docker&logoColor=white&labelColor=3a3a3a)](#quick-start)
</div>

Give a dose, see the curve. Or name the target range and get the dose. An interactive simulator built on one- and two-compartment pharmacokinetics, with literature-based parameters and an endogenous magnesium baseline.

<p align="center">
  <img src="docs/images/app/tour.gif" width="850" alt="Tour of the dashboard: Home, one compartment, repeated dosing, dose planner, renal wasting, Monte Carlo">
</p>

## What you can do

The menu is grouped by who is being simulated: **Healthy adult**, **Kidney disease** and **Population**. The Home page explains magnesium and where to start.

- Compare IV bolus, IV infusion, oral citrate and oral oxide in a 1- or 2-compartment model.
- Repeat doses and watch magnesium accumulate to a steady state, with peak and trough.
- Plan a dose: the inverse question, solved exactly. Which dose or infusion rate keeps the level in the window?
- Change kidney function with an eGFR slider that slows clearance.
- Compare Gitelman, Bartter 4, EAST/SeSAME and CNNM2 wasting against a healthy person.
- Run a Monte Carlo over hundreds of virtual adults to see how results spread.

## Quick start

Needs Python 3.10+. Run from the repository root.

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py             # opens http://localhost:8501
```

With Docker:

```bash
docker build -t mg-pk . && docker run --rm -p 8501:8501 mg-pk
```

Or try it in the browser without installing anything:

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/BinaryWiz4rd/magnesium-pharmacokinetics)

There is also a command-line runner that prints the metrics and saves a plot: `python -m mg_pk_model.interfaces.cli`.

## How the dosage planner works

The models are linear in dose, so concentration = baseline + dose × response to 1 mg. Staying inside the window then needs `dose ≥ (low − baseline) / min(response)` and `dose ≤ (high − baseline) / max(response)`: an exact range, no search. eGFR scales clearance by `1 − 0.9 (1 − eGFR/100)`; the 90% renal share is a modelling assumption (`domain/kidney.py`).

## Development

For general testing:

```bash
python -m pip install pytest
python -m pytest -m "not browser"
```

There is also a browser smoke test that clicks through every page in real Chromium:

```bash
python -m pip install playwright
python -m playwright install chromium
python -m pytest -m browser
```

What's more is that CI runs on every push and weekly, on Python 3.10 to 3.12, the oldest and newest Streamlit and Plotly, and the browser test.

`python scripts/make_preview.py` regenerates the GIF above.

More: [project report (PDF)](docs/Mg_PK_LabReport.pdf), [architecture](docs/ARCHITECTURE.md), [UI design](docs/UI_DESIGN.md).

Defaults: 70 kg, half-life 30 h at eGFR 100, baseline 0.85 mmol/L, target window 0.85–1.10 mmol/L (a project assumption, not a clinical standard), citrate bioavailability 0.31, oxide 0.055.

## Disclaimer

For education, modelling and research only. Not for clinical decisions, treatment or medical advice.