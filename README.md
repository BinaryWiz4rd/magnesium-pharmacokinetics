<div align="center">
  <h1>Magnesium pharmacokinetics simulator</h1>
  <p><i> 1C + 2C + population pharmacokinetics via monte carlo simulation dashboard</i></p>

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)](https://streamlit.io/)
[![PK Modeling](https://img.shields.io/badge/PK-Modeling-green)](#)
[![Monte Carlo](https://img.shields.io/badge/Monte%20Carlo-Population%20Simulation-orange)](#)
</div>

An interactive Python tool for simulating magnesium concentration-time profiles using one-compartment and two-compartment PK models with Monte Carlo population variability analysis.

This project combines systemic magnesium levels over time based on literature-derived pharmacokinetic parameters while accounting for endogenous baseline magnesium concentrations. It also has a Streamlit dashboard with interactive charts (hover, zoom, legend toggling), a Home page that explains magnesium and the project, and a grouped menu: **Healthy adult**, **Kidney disease** and **Population**. See [docs/UI_DESIGN.md](docs/UI_DESIGN.md) for the design rationale.

---

## Project report/documentation & medical background
This simulator is based on a detailed medical and mathematical report that explains the theory behind the code. If you want to see the equations and clinical research used to build this tool, you can check it out here:

**[Project report (PDF)](docs/Mg_PK_LabReport.pdf)** *(Note: The file is a large binary PDF. Click the link and download to open it).*

Inside the report, you will find:
- **The math behind the models:** The exact systems of differential equations used to calculate how magnesium moves between the blood and tissues ($1\text{-compartment}$ vs $2\text{-compartment}$ modeling).
- **Genetic kidney disorders:** A breakdown of how specific mutations (like Gitelman, Bartter, EAST/SeSAME, and CNNM2) cause the kidneys to waste magnesium, which explains the baseline drops in the simulator.

And a lot more 🧸

---

## Features

- **1-Compartment model** for IV bolus, IV infusion, oral magnesium citrate, and oral magnesium oxide
- **2-Compartment model** with configurable central/peripheral distribution and intercompartmental clearance
- **Monte Carlo population simulation** with inter-individual variability
- **Repeated dosing** with accumulation, steady-state peak and trough, and time to steady state (superposition of single doses)
- **Dose planner**: the inverse question, solved exactly. What dose or infusion rate keeps plasma magnesium inside the window for X hours, or between repeated doses?
- **Kidney function (eGFR)** input that scales clearance on the healthy-adult pages, the Population page and the renal-wasting pages
- **Genetic Renal Wasting Analysis** for inherited tubulopathies affecting renal magnesium handling
- **Real-time parameter adjustment** through an interactive Streamlit dashboard
- **Automatic PK metric calculation** including Cmax, Tmax, and AUC
- **CLI runner** for reproducible simulations and figure generation

---

## Screenshots

### 1-Compartment Model
IV bolus, IV infusion, oral citrate, and oral oxide simulations with real-time parameter adjustment.
<p align="center">
  <img src="docs/images/models/1_compartment.png" width="850" alt="1-Compartment Magnesium Simulation">
</p>

### 2-Compartment Model
Biphasic alpha/beta kinetics with adjustable central volume ($V_c$), peripheral volume ($V_p$), and intercompartmental clearance ($Q$). Includes direct numerical comparison with the 1-compartment model.
<p align="center">
  <img src="docs/images/models/2_compartment.png" width="850" alt="2-Compartment Biphasic Magnesium Simulation">
</p>

### Monte Carlo Population Analysis
Population variability metrics accounting for individual variations in body weight, drug half-life, total volume of distribution, physiological bioavailability, and absorption rate constants ($K_a$). Displays the 5th, 50th, and 95th percentile concentration bands over time.
<p align="center">
  <img src="docs/images/population/monte_carlo.png" width="850" alt="Monte Carlo Population Simulation">
</p>

### Genetic Renal Wasting Analysis

This is a dedicated dashboard tab (Renal wasting) for analyzing magnesium pharmacokinetics in inherited renal magnesium wasting disorders. It compares a healthy reference profile with Gitelman syndrome, Bartter syndrome type 4, EAST/SeSAME syndrome, and CNNM2-related renal magnesium wasting.

The model uses disease-specific baseline magnesium concentrations and renal wasting factors in a transparent 2-compartment simulation. It supports IV bolus, IV infusion, oral magnesium citrate, and oral magnesium oxide, so the user can compare how different routes affect peak concentration, therapeutic-window exposure, and return toward a pathological baseline.

Key assumptions in this tab:

- Disease-specific baseline plasma magnesium levels
- Increased renal magnesium elimination for each tubulopathy
- Route-specific absorption and bioavailability for oral citrate and oxide
- 48-hour concentration-time profiling
- Therapeutic window overlay at 0.85-1.10 mmol/L

#### Route comparison examples

<p align="center">
  <img src="docs/images/renal_wasting/iv_bolus.png" width="850" alt="Genetic renal wasting IV bolus simulation">
</p>

<p align="center">
  <img src="docs/images/renal_wasting/iv_infusion.png" width="850" alt="Genetic renal wasting IV infusion simulation">
</p>

<p align="center">
  <img src="docs/images/renal_wasting/oral_citrate.png" width="850" alt="Genetic renal wasting oral citrate simulation">
</p>

<p align="center">
  <img src="docs/images/renal_wasting/oral_oxide.png" width="850" alt="Genetic renal wasting oral oxide simulation">
</p>

### CLI Output

The standalone CLI runner generates publication-style comparison plots and prints PK metrics directly to the terminal.

<p align="center">
  <img src="https://github.com/user-attachments/assets/ae107a10-2dea-4f45-b28a-16a61dc04dc4" width="1000">
</p>

Cmax, Tmax, and AUC are automatically calculated for every simulated scenario.

```text
1C metrics
  IV bolus (1C):       Cmax 1.4378 mmol/L   Tmax 0.00 h   AUC 57.85 mmol*h/L
  IV infusion (1C):    Cmax 1.4109 mmol/L   Tmax 4.04 h   AUC 57.45 mmol*h/L
  Oral citrate (1C):   Cmax 0.9493 mmol/L   Tmax 4.14 h   AUC 43.93 mmol*h/L
  Oral oxide (1C):     Cmax 0.8660 mmol/L   Tmax 8.27 h   AUC 41.34 mmol*h/L

2C metrics
  IV bolus (2C):       Cmax 2.3194 mmol/L   Tmax 0.00 h   AUC 57.83 mmol*h/L
  IV infusion (2C):    Cmax 1.5858 mmol/L   Tmax 3.94 h   AUC 57.44 mmol*h/L
  Oral citrate (2C):   Cmax 0.9787 mmol/L   Tmax 1.64 h   AUC 43.93 mmol*h/L
  Oral oxide (2C):     Cmax 0.8665 mmol/L   Tmax 4.62 h   AUC 41.34 mmol*h/L
```
(The CLI prints a longer, multi-line version of this table plus a short analysis computed from the results.)

---

## Setup

Requires **Python 3.10+** (check with `python --version`; on Windows `py --version` also works).
Run all commands from the repository root (the folder containing `streamlit_app.py`).

### 1. Create and activate a virtual environment (recommended)

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

When active, your prompt starts with `(.venv)`.

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt      # numpy, matplotlib, streamlit, plotly  (enough to run the app)
python -m pip install pytest                   # only needed for the tests
```

Alternative, as an installable package (also registers the `mg-pk` command):

```bash
python -m pip install -e ".[dev]"              # app + CLI + pytest
```

Works with NumPy 1.x and 2.x.

---

## How to run?

### Interactive dashboard (recommended)

```bash
python -m streamlit run streamlit_app.py
```

Opens http://localhost:8501 in your browser. (`streamlit run streamlit_app.py` works too once the environment is active.)

### CLI

```bash
python -m mg_pk_model.interfaces.cli                 # prints the report, saves pk_simulation_plot.png
python -m mg_pk_model.interfaces.cli -o plot.png     # choose the output file
python -m mg_pk_model.interfaces.cli --no-plot       # metrics only
```

### Tests

```bash
python -m pytest
```

### Troubleshooting

| Symptom | Fix |
|---|---|
| `'pytest' / 'streamlit' is not recognized` | Dependencies are not installed in the active environment. Do step 2, and use `python -m pytest` / `python -m streamlit ...`. |
| `No module named streamlit` (or `numpy`, `matplotlib`) | You installed into a different Python. Activate `.venv` first (prompt shows `(.venv)`), then re-run step 2. |
| `No module named mg_pk_model` | Run from the repository root, not from inside `mg_pk_model/`. |
| `python` not found on Windows | Use `py -m venv .venv` (the Python launcher), or reinstall Python with "Add to PATH" ticked. |
| Activation script blocked | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, then retry. |

---

## Dashboard pages

The menu is grouped by *who* is being simulated, and each group has its own accent colour (blue = healthy adult, vermilion = kidney disease, green = population). Healthy-adult pages never show disease controls, and the Kidney disease pages have their own controls instead of the healthy sidebar.

| Group | Page | Question it answers |
|---|---|---|
| Start here | Home | What is magnesium, what is this project for, where do I go? |
| Healthy adult | One compartment | How do the four routes compare if the body is one pool? |
| Healthy adult | Two compartment | What changes once tissue distribution is modelled? |
| Healthy adult | Repeated dosing | What happens to the level if I keep dosing? Accumulation, steady state, trough |
| Healthy adult | Dose planner | What dose or infusion rate keeps the level inside the window? |
| Kidney disease | Compare conditions | How do inherited tubulopathies (and reduced eGFR) change the response to one dose? |
| Kidney disease | Repeated dosing and planner | The same two tools for a person with one of those conditions |
| Population | Monte Carlo | How much do results vary between people? |

### Kidney function

`eGFR` (reference 100 mL/min/1.73 m², which changes nothing) multiplies clearance by `1 - 0.9 * (1 - eGFR/100)`: 90% of clearance is assumed to follow eGFR and 10% not to. This is a modelling assumption, not a fitted relationship; it is defined in `domain/kidney.py`. Baseline magnesium is not changed by kidney function.

### Dose planner

Because the models are linear in dose, `concentration = baseline + dose x u(t)`, and "stay inside [low, high] over a span" gives the feasible dose range directly: `dose >= (low - baseline) / min(u)` and `dose <= (high - baseline) / max(u)`. Two goals are offered: hold the window for X hours after one dose (continuous infusion for the infusion route, reported as mg/h), or keep the whole steady-state interval inside the window. When no dose fits, the page says why and, for the hold goal, suggests the earliest start that would work. Answers above 1000 mg are flagged: the model has no saturation or gut tolerability.

---

## Project structure

The code follows Clean Architecture: dependencies point inwards only
(`interfaces -> application -> domain`). Details and rationale: **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**.

```text
mg_pk_model/
├── domain/          # PK maths & rules (numpy only): models, parameters, metrics, population, renal catalogue, kidney, steady state, dose finding
├── application/     # use cases + input/output DTOs: compare_models, run_population_simulation, simulate_renal_wasting, simulate_repeated_dosing, plan_hold_window, plan_steady_state
└── interfaces/      # delivery mechanisms: plotting (matplotlib), cli, web (Streamlit)
.streamlit/config.toml  # dashboard colour theme
streamlit_app.py     # dashboard entry point
tests/               # domain / application / interface tests (+ golden regression values)
```

---

## Key parameters

| Parameter | Default | Range (Dashboard) |
|------------|------------|------------|
| Body weight | 70 kg | 40–120 kg |
| Elimination t½ (at normal kidneys) | 30 h | 10–50 h |
| eGFR | 100 mL/min/1.73 m² | 5–130 |
| Vd (1-compartment) | 0.50 L/kg | Fixed |
| Vc (2-compartment central) | 0.20 L/kg | 0.10–0.40 L/kg |
| Vp (2-compartment peripheral) | 0.30 L/kg | 0.10–0.60 L/kg |
| Q (intercompartmental) | 0.12 L/h/kg | 0.02–0.50 L/h/kg |
| IV dose | 500 mg | 100–1000 mg |
| IV infusion duration | 4 h | 0.5–12 h |
| Oral dose (citrate / oxide) | 300 mg | 100–1000 mg |
| Mg citrate bioavailability | 0.31 | 0.10–0.50 |
| Therapeutic window | 0.85–1.10 mmol/L | Fixed |
| Baseline plasma Mg | 0.85 mmol/L | Fixed |

### Genetic renal wasting defaults

| Condition | Baseline Mg | Renal wasting factor |
|------------|------------|------------|
| Healthy | 0.85 mmol/L | 1.0 |
| Gitelman syndrome | 0.55 mmol/L | 2.5 |
| Bartter syndrome type 4 | 0.45 mmol/L | 7.0 |
| EAST/SeSAME syndrome | 0.50 mmol/L | 5.0 |
| CNNM2-related renal wasting | 0.40 mmol/L | 6.0 |

---

## Disclaimer

This project is intended for educational, modeling, and research purposes only. It is not intended for clinical decision-making, patient treatment, or medical advice.