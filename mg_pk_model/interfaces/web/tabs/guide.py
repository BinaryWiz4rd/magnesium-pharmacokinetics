from __future__ import annotations

import streamlit as st

from ....domain.reference_data import (
    BASELINE_MMOL_L,
    MAGNESIUM_CITRATE,
    MAGNESIUM_OXIDE,
    THERAPEUTIC_WINDOW as WINDOW,
)


def render() -> None:
    st.markdown("#### What this tool does")
    st.markdown(
        "It simulates plasma magnesium (mmol/L) for 48 hours after a dose, using one- and "
        "two-compartment pharmacokinetic models with parameters taken from the literature. "
        f"Every curve starts at an endogenous baseline of {BASELINE_MMOL_L} mmol/L. "
        f"The grey band on each chart is the therapeutic window, {WINDOW.low}\u2013{WINDOW.high} mmol/L."
    )

    st.markdown("#### How to use it")
    st.markdown(
        "1. Set the patient and the doses in the sidebar. Charts update as you move a slider.\n"
        "2. Pick the tab that matches your question (below).\n"
        "3. Read the curve against the grey band (hover for exact values; drag to zoom, double-click to reset), then check the table."
    )

    st.markdown("#### Which tab answers which question")
    st.markdown(
        "| Tab | Question it answers | Driven by |\n"
        "|---|---|---|\n"
        "| One compartment | How do IV bolus, IV infusion, oral citrate and oral oxide compare if the body is one pool? | Sidebar |\n"
        "| Two compartment | What changes once distribution into tissue is modelled? | Sidebar |\n"
        "| Population | How much do results vary between people? | Sidebar and its own settings |\n"
        "| Renal wasting | How do inherited kidney conditions change the response to the same dose? | Its own controls only |"
    )

    st.markdown("#### Reading the numbers")
    st.markdown(
        "- **Cmax**: the highest plasma concentration reached.\n"
        "- **Tmax**: the time at which Cmax occurs.\n"
        "- **AUC**: total exposure, the area under the concentration curve (mmol\u00b7h/L).\n"
        "- **Bioavailability (F)**: the share of an oral dose that reaches plasma. "
        f"Citrate {MAGNESIUM_CITRATE.bioavailability}, oxide {MAGNESIUM_OXIDE.bioavailability}.\n"
        "- **Alpha and beta**: the fast (redistribution) and slow (elimination) decline rates of the two-compartment model.\n"
        "- **CV**: coefficient of variation, how widely a parameter spreads across the virtual population."
    )

    with st.expander("Assumptions and limits"):
        st.markdown(
            "- Plasma magnesium is the baseline plus the drug-derived rise; the body does not adjust the baseline in response.\n"
            "- Elimination is first-order. The two-compartment model shares the one-compartment clearance, so both models "
            "give almost the same total exposure and differ in the shape of the curve.\n"
            "- The Renal wasting tab uses its own clearance model and disease-specific baselines. The sidebar does not apply to it.\n"
            "- Population results come from random sampling; the same seed always gives the same virtual patients.\n"
            "- The equations and sources are in the project report (`docs/Mg_PK_LabReport.pdf`).\n"
            "- Educational and research use only. Not for diagnosis, treatment or dosing decisions."
        )