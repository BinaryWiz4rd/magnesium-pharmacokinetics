from __future__ import annotations

import streamlit as st

from ...application.scenario import DosingRegimen, PatientProfile, Scenario
from ...domain.reference_data import (
    DEFAULT_HALF_LIFE_H,
    DEFAULT_INFUSION_DURATION_H,
    DEFAULT_IV_DOSE_MG,
    DEFAULT_ORAL_DOSE_MG,
    DEFAULT_WEIGHT_KG,
    MAGNESIUM_CITRATE,
    TWO_COMPARTMENT_REFERENCE as REF,
    TwoCompartmentReference,
)

_DEFAULTS: dict[str, float] = {
    "sb_weight": DEFAULT_WEIGHT_KG,
    "sb_half_life": DEFAULT_HALF_LIFE_H,
    "sb_iv_dose": DEFAULT_IV_DOSE_MG,
    "sb_infusion_h": DEFAULT_INFUSION_DURATION_H,
    "sb_citrate_dose": DEFAULT_ORAL_DOSE_MG,
    "sb_citrate_f": MAGNESIUM_CITRATE.bioavailability,
    "sb_oxide_dose": DEFAULT_ORAL_DOSE_MG,
    "sb_vc": REF.central_volume_l_per_kg,
    "sb_vp": REF.peripheral_volume_l_per_kg,
    "sb_q": REF.intercompartmental_clearance_l_per_h_per_kg,
}


def _reset() -> None:
    for key, value in _DEFAULTS.items():
        st.session_state[key] = value


def render_sidebar() -> Scenario:
    sb = st.sidebar
    sb.markdown("### Scenario")
    sb.caption("Drives the One compartment, Two compartment and Population tabs. Renal wasting has its own controls.")

    with sb.expander("Patient", expanded=True):
        weight = st.slider(
            "Body weight (kg)", 40.0, 120.0, _DEFAULTS["sb_weight"], 1.0, key="sb_weight",
            help="Scales every volume and clearance in the model (per-kg parameters).",
        )
        half_life = st.slider(
            "Elimination half-life (h)", 10.0, 50.0, _DEFAULTS["sb_half_life"], 1.0, key="sb_half_life",
            help="Time for the drug-derived part of plasma magnesium to halve once distribution is complete.",
        )

    with sb.expander("IV dosing", expanded=True):
        iv_dose = st.slider(
            "Dose, elemental Mg (mg)", 100.0, 1000.0, _DEFAULTS["sb_iv_dose"], 50.0, key="sb_iv_dose",
            help="Used for both IV bolus and IV infusion.",
        )
        infusion_h = st.slider(
            "Infusion duration (h)", 0.5, 12.0, _DEFAULTS["sb_infusion_h"], 0.5, key="sb_infusion_h",
            help="Same dose, spread over longer: a lower, later peak.",
        )

    with sb.expander("Oral dosing", expanded=True):
        citrate_dose = st.slider(
            "Mg citrate dose (mg)", 100.0, 1000.0, _DEFAULTS["sb_citrate_dose"], 50.0, key="sb_citrate_dose",
        )
        citrate_f = st.slider(
            "Mg citrate bioavailability", 0.10, 0.50, _DEFAULTS["sb_citrate_f"], 0.01, key="sb_citrate_f",
            help="Fraction of the oral dose that reaches plasma (0.31 is the literature default).",
        )
        oxide_dose = st.slider(
            "Mg oxide dose (mg)", 100.0, 1000.0, _DEFAULTS["sb_oxide_dose"], 50.0, key="sb_oxide_dose",
            help="Oxide bioavailability is fixed at 0.055 (poorly absorbed).",
        )

    with sb.expander("Distribution (two-compartment)", expanded=False):
        vc = st.slider(
            "Central volume Vc (L/kg)", 0.10, 0.40, _DEFAULTS["sb_vc"], 0.01, key="sb_vc",
            help="Blood and fast-equilibrating tissue. A smaller Vc gives a higher initial peak.",
        )
        vp = st.slider(
            "Peripheral volume Vp (L/kg)", 0.10, 0.60, _DEFAULTS["sb_vp"], 0.01, key="sb_vp",
            help="Slowly equilibrating tissue (e.g. bone, muscle).",
        )
        q = st.slider(
            "Intercompartmental clearance Q (L/h/kg)", 0.02, 0.50, _DEFAULTS["sb_q"], 0.01, key="sb_q",
            help="How quickly magnesium moves between central and peripheral compartments.",
        )

    sb.button("Reset to defaults", on_click=_reset, use_container_width=True)

    dosing = DosingRegimen(
        iv_dose_mg=iv_dose, infusion_duration_h=infusion_h,
        citrate_dose_mg=citrate_dose, oxide_dose_mg=oxide_dose,
    ).with_citrate_bioavailability(citrate_f)
    return Scenario(
        patient=PatientProfile(weight_kg=weight, half_life_h=half_life),
        dosing=dosing,
        distribution=TwoCompartmentReference(vc, vp, q),
    )