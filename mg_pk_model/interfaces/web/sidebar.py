"""Settings for the healthy reference person, shared by the healthy-adult and Population pages."""

from __future__ import annotations

import streamlit as st

from ...application.scenario import DosingRegimen, PatientProfile, Scenario
from ...domain.kidney import REFERENCE_EGFR_ML_MIN, kdigo_stage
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
from . import state

_DEFAULTS: dict[str, float] = {
    "sb_weight": DEFAULT_WEIGHT_KG,
    "sb_half_life": DEFAULT_HALF_LIFE_H,
    "sb_egfr": REFERENCE_EGFR_ML_MIN,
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
    state.reset(_DEFAULTS)


def render_sidebar() -> Scenario:
    sb = st.sidebar
    sb.divider()
    sb.markdown("### Healthy adult settings")
    sb.caption("Shared by every Healthy adult page and by Population. The Kidney disease pages have their own controls.")

    with sb.expander("Person", expanded=True):
        weight = state.slider(
            "sb_weight", "Body weight (kg)", 40.0, 120.0, _DEFAULTS["sb_weight"], 1.0,
            help="Scales every volume and clearance in the model (per-kg parameters).",
        )
        half_life = state.slider(
            "sb_half_life", "Elimination half-life at normal kidneys (h)", 10.0, 50.0, _DEFAULTS["sb_half_life"], 1.0,
            help="Time for the drug-derived part of plasma magnesium to halve once distribution is complete, "
                 "at the reference eGFR. Kidney function below changes the half-life that is actually used.",
        )

    with sb.expander("Kidney function", expanded=True):
        egfr = state.slider(
            "sb_egfr", "eGFR (mL/min/1.73 m\u00b2)", 5.0, 130.0, _DEFAULTS["sb_egfr"], 1.0,
            help=f"Estimated glomerular filtration rate. {REFERENCE_EGFR_ML_MIN:.0f} is the reference (normal) value and "
                 "changes nothing. Lower values slow magnesium clearance, which lengthens the half-life and raises exposure. "
                 "Model assumption: 90% of clearance follows eGFR.",
        )
        profile = PatientProfile(weight_kg=weight, half_life_h=half_life, egfr_ml_min=egfr)
        st.caption(
            f"{kdigo_stage(egfr)}. Clearance x{profile.clearance_factor:.2f}, "
            f"effective half-life {profile.effective_half_life_h:.0f} h."
        )

    with sb.expander("IV dosing", expanded=False):
        iv_dose = state.slider(
            "sb_iv_dose", "Dose, elemental Mg (mg)", 100.0, 1000.0, _DEFAULTS["sb_iv_dose"], 50.0,
            help="Used for both IV bolus and IV infusion.",
        )
        infusion_h = state.slider(
            "sb_infusion_h", "Infusion duration (h)", 0.5, 12.0, _DEFAULTS["sb_infusion_h"], 0.5,
            help="Same dose, spread over longer: a lower, later peak.",
        )

    with sb.expander("Oral dosing", expanded=False):
        citrate_dose = state.slider("sb_citrate_dose", "Mg citrate dose (mg)", 100.0, 1000.0, _DEFAULTS["sb_citrate_dose"], 50.0)
        citrate_f = state.slider(
            "sb_citrate_f", "Mg citrate bioavailability", 0.10, 0.50, _DEFAULTS["sb_citrate_f"], 0.01,
            help="Fraction of the oral dose that reaches plasma (0.31 is the literature default).",
        )
        oxide_dose = state.slider(
            "sb_oxide_dose", "Mg oxide dose (mg)", 100.0, 1000.0, _DEFAULTS["sb_oxide_dose"], 50.0,
            help="Oxide bioavailability is fixed at 0.055 (poorly absorbed).",
        )

    with sb.expander("Distribution (two-compartment)", expanded=False):
        vc = state.slider(
            "sb_vc", "Central volume Vc (L/kg)", 0.10, 0.40, _DEFAULTS["sb_vc"], 0.01,
            help="Blood and fast-equilibrating tissue. A smaller Vc gives a higher initial peak.",
        )
        vp = state.slider(
            "sb_vp", "Peripheral volume Vp (L/kg)", 0.10, 0.60, _DEFAULTS["sb_vp"], 0.01,
            help="Slowly equilibrating tissue (e.g. bone, muscle).",
        )
        q = state.slider(
            "sb_q", "Intercompartmental clearance Q (L/h/kg)", 0.02, 0.50, _DEFAULTS["sb_q"], 0.01,
            help="How quickly magnesium moves between central and peripheral compartments.",
        )

    sb.button("Reset to defaults", on_click=_reset, use_container_width=True)

    dosing = DosingRegimen(
        iv_dose_mg=iv_dose, infusion_duration_h=infusion_h,
        citrate_dose_mg=citrate_dose, oxide_dose_mg=oxide_dose,
    ).with_citrate_bioavailability(citrate_f)
    return Scenario(patient=profile, dosing=dosing, distribution=TwoCompartmentReference(vc, vp, q))