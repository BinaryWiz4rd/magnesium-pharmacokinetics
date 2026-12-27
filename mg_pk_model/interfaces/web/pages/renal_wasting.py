from __future__ import annotations

import streamlit as st

from ....application.use_cases import simulate_renal_wasting
from ....domain.kidney import REFERENCE_EGFR_ML_MIN, clearance_factor, kdigo_stage
from ....domain.metrics import hours_in_window
from ....domain.reference_data import MAGNESIUM_CITRATE, MAGNESIUM_OXIDE, THERAPEUTIC_WINDOW as WINDOW
from ....domain.routes import RouteKind
from ...labels import ROUTE_LABELS
from .. import state
from ..charts import renal_wasting_chart
from ..components import data_table, note, page_header, show_chart
from ..sections import DISEASE

_ROUTES = [RouteKind.IV_INFUSION, RouteKind.IV_BOLUS, RouteKind.ORAL_CITRATE, RouteKind.ORAL_OXIDE]

_ROUTE_NOTE = {
    RouteKind.IV_BOLUS: "An <b>IV bolus</b> delivers the whole dose at once, so it gives the highest peaks.",
    RouteKind.IV_INFUSION: "An <b>IV infusion</b> delivers the whole dose but more slowly, so peaks are lower and later than a bolus.",
    RouteKind.ORAL_CITRATE: f"<b>Oral citrate</b> is only partly absorbed (assumed {MAGNESIUM_CITRATE.bioavailability:.0%}), so its effect is modest.",
    RouteKind.ORAL_OXIDE: f"<b>Oral oxide</b> is poorly absorbed (assumed {MAGNESIUM_OXIDE.bioavailability:.1%}), so it barely moves plasma magnesium.",
}


def render() -> None:
    page_header(
        DISEASE, "Renal wasting: compare conditions",
        "How inherited kidney conditions that waste magnesium change the response to the same dose, "
        "compared with a healthy person: Gitelman syndrome, Bartter syndrome type 4, EAST/SeSAME syndrome and CNNM2-related wasting.",
        "Own controls below. The sidebar does not apply here: each condition has its own baseline and clearance.",
    )

    col1, col2 = st.columns(2, gap="large")
    with col1:
        route = state.select("rw_route", "Administration route", _ROUTES, RouteKind.IV_INFUSION, format_func=ROUTE_LABELS.get)
        dose = state.slider("rw_dose", "Elemental magnesium dose (mg)", 100, 1000, 300, 50)
    with col2:
        weight = state.slider("rw_weight", "Patient weight (kg)", 40, 120, 70, 1)
        duration = state.slider("rw_infusion", "IV infusion duration (h)", 1, 12, 4, 1, help="Only used for the IV infusion route.")
    egfr = state.slider(
        "rw_egfr", "Kidney filtration, eGFR (mL/min/1.73 m\u00b2)", 5, 130, int(REFERENCE_EGFR_ML_MIN), 1,
        help="Applied on top of each condition's own wasting factor, and to the healthy curve too. "
             f"{REFERENCE_EGFR_ML_MIN:.0f} is the reference value and changes nothing.",
    )
    if egfr != REFERENCE_EGFR_ML_MIN:
        st.caption(f"{kdigo_stage(egfr)}. Clearance of every curve is multiplied by x{clearance_factor(egfr):.2f}.")

    result = simulate_renal_wasting(route, float(dose), float(weight), float(duration), egfr_ml_min=float(egfr))
    title = f"{ROUTE_LABELS[route]}, {dose} mg elemental Mg"
    show_chart(renal_wasting_chart(result, title))

    st.markdown("#### Condition comparison")
    rows = [
        (p.condition, p.curve, hours_in_window(p.curve.time_h, p.curve.concentration, WINDOW))
        for p in result.profiles
    ]
    data_table(
        {
            "Baseline (mmol/L)": [f"{c.baseline_mmol_l:.2f}" for c, _, _ in rows],
            "Wasting factor": [f"{c.clearance_factor:g}\u00d7" for c, _, _ in rows],
            "Cmax (mmol/L)": [f"{k.metrics.cmax:.3f}" for _, k, _ in rows],
            "At 48 h (mmol/L)": [f"{k.concentration[-1]:.3f}" for _, k, _ in rows],
            "Hours in window": [f"{h:.1f}" for _, _, h in rows],
        },
        index=[c.name for c, _, _ in rows],
        index_name="Condition",
    )

    healthy = [h for c, _, h in rows if c.clearance_factor == 1.0]
    affected = [(c, h) for c, _, h in rows if c.clearance_factor != 1.0]
    never = sum(1 for _, h in affected if h == 0)
    window_text = (
        f"Healthy spends <b>{healthy[0]:.1f} h</b> inside the therapeutic window "
        f"({WINDOW.low:.2f}\u2013{WINDOW.high:.2f} mmol/L) over 48 h. "
    )
    if never == len(affected):
        window_text += "None of the affected conditions reach it at this dose."
    else:
        window_text += (
            f"The affected conditions spend between <b>{min(h for _, h in affected):.1f}</b> and "
            f"<b>{max(h for _, h in affected):.1f} h</b>"
            + (f"; {never} of {len(affected)} never reach it." if never else ".")
        )
    note(
        "Reading this result",
        bullets=[
            window_text,
            "Affected patients start from a lower baseline and clear magnesium faster (the wasting factor multiplies healthy clearance), "
            "so they fall back toward that lower baseline sooner than the healthy curve does.",
            _ROUTE_NOTE[route],
            "Next step: the <b>Repeated dosing and planner</b> page asks what regimen would keep a given condition inside the window.",
        ],
        section=DISEASE,
    )
