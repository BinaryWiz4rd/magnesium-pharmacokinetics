from __future__ import annotations

import streamlit as st

from ....application.scenario import DosingRegimen
from ....application.subjects import condition_subject
from ....domain.kidney import REFERENCE_EGFR_ML_MIN, clearance_factor, kdigo_stage
from ....domain.renal import RENAL_CONDITIONS
from .. import state
from ..components import page_header
from ..sections import DISEASE
from .dosing_views import dose_planner_view, repeated_dosing_view

_CONDITIONS = [c for c in RENAL_CONDITIONS if c.clearance_factor != 1.0]


def render() -> None:
    page_header(
        DISEASE, "Repeated dosing and planner",
        "The healthy-adult tools, for a person with an inherited renal magnesium-wasting condition: what happens when doses "
        "are repeated, and what dose would keep this person inside the window.",
        "Own controls below. The sidebar does not apply here.",
    )
    c1, c2 = st.columns(2, gap="large")
    with c1:
        condition = state.select("dd_condition", "Condition", _CONDITIONS, _CONDITIONS[0], format_func=lambda c: c.name)
        weight = state.slider("dd_weight", "Patient weight (kg)", 40, 120, 70, 1)
    with c2:
        egfr = state.slider("dd_egfr", "Kidney filtration, eGFR (mL/min/1.73 m\u00b2)", 5, 130, int(REFERENCE_EGFR_ML_MIN), 1,
                            help=f"{REFERENCE_EGFR_ML_MIN:.0f} is the reference value and changes nothing.")
        infusion = state.slider("dd_infusion", "IV infusion duration (h)", 1, 12, 4, 1, help="Only used for the IV infusion route.")
    st.caption(
        f"{condition.name}: baseline {condition.baseline_mmol_l:.2f} mmol/L, clearance x{condition.clearance_factor:g} (wasting)"
        + (f", x{clearance_factor(egfr):.2f} (kidney filtration, {kdigo_stage(egfr)})." if egfr != REFERENCE_EGFR_ML_MIN else ".")
        + " Two-compartment model."
    )

    subject = condition_subject(condition, float(weight), float(egfr))
    tab_repeat, tab_plan = st.tabs(["Repeated dosing", "Dose planner"])
    with tab_repeat:
        dose = state.slider("dd_dose", "Dose per administration, elemental Mg (mg)", 100, 1000, 300, 50)
        regimen = DosingRegimen.uniform(float(dose), float(infusion))
        repeated_dosing_view(subject, regimen, DISEASE, key="ddr")
    with tab_plan:
        dose_planner_view(subject, DosingRegimen.uniform(1.0, float(infusion)), DISEASE, key="ddp")
