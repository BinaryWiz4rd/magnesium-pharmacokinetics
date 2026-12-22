# Architecture

The project follows clean architecture type. Source code dependencies point inwards only:

```
 interfaces  ──►  application  ──►  domain
 (CLI, Streamlit,   (use cases,       (PK rules & maths;
  matplotlib)        DTOs, factories)   numpy + stdlib only)
```

This is enforced by convention; this one-liner checks it:
`grep -rnE "^\s*(from|import) .*(interfaces|streamlit|matplotlib)" mg_pk_model/domain mg_pk_model/application` must print nothing.

## Folder structure

```
mg_pk_model/
├── domain/                        # Enterprise rules. No I/O, no UI, no plotting.
│   ├── reference_data.py          # literature constants as typed frozen objects (single source of truth)
│   ├── routes.py                  # ModelType, RouteKind enums
│   ├── administration.py          # IVBolus, IVInfusion, OralDose value objects (validated)
│   ├── parameters.py              # OneCompartmentParams, TwoCompartmentParams (+ hybrid constants)
│   ├── models/                    # CompartmentModel protocol + 1C / 2C implementations (Strategy)
│   ├── simulation.py              # simulate(model, administration, t, baseline)
│   ├── metrics.py                 # Cmax/Tmax/AUC, time-to-threshold, population summary
│   ├── population.py              # virtual patients + injected-RNG sampling
│   ├── renal.py                   # RenalCondition catalogue (data, not if/elif)
│   ├── units.py, validation.py
├── application/                   # Use cases: orchestrate the domain for a user goal.
│   ├── scenario.py                # input DTOs (PatientProfile, DosingRegimen, Scenario)
│   ├── results.py                 # output DTOs (ModelComparison, PopulationResult, ...)
│   ├── factories.py               # Scenario -> domain models
│   └── use_cases/                 # compare_models, run_population_simulation, simulate_renal_wasting
└── interfaces/                    # Frameworks & delivery. Only layer that imports matplotlib/streamlit.
    ├── labels.py                  # display names
    ├── plotting/                  # themes.py + figures.py (return Figure objects, no side effects)
    ├── cli/                       # report.py (pure text formatting), main.py
    └── web/                       # Streamlit: app.py, sidebar.py, tabs/*, components.py, theme.css
streamlit_app.py                   # 3-line entry point
tests/                             # mirrors the layers
```

## How to extend

* **New route** (e.g. IM): add an `Administration` dataclass, one method on each model, one branch in `simulate`, a `RouteKind`.
* **New structural model** (e.g. 3-compartment): one class implementing `CompartmentModel`; add a `ModelType`.
* **New front-end** (REST API, notebook): call the use cases in `application/use_cases`; nothing else changes.
* **New renal condition**: append a `RenalCondition` to `RENAL_CONDITIONS`.