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


def render_sidebar() -> Scenario:
    sb = st.sidebar
    sb.header("Patient Data")
    weight = sb.slider("Body weight (kg)", 40.0, 120.0, DEFAULT_WEIGHT_KG, 1.0)
    half_life = sb.slider("Elimination half-life (h)", 10.0, 50.0, DEFAULT_HALF_LIFE_H, 1.0)

    sb.markdown("---")
    sb.header("IV Dosing")
    iv_dose = sb.slider("IV dose - elemental Mg (mg)", 100.0, 1000.0, DEFAULT_IV_DOSE_MG, 50.0)
    infusion_h = sb.slider("IV infusion duration (h)", 0.5, 12.0, DEFAULT_INFUSION_DURATION_H, 0.5)

    sb.markdown("---")
    sb.header("Oral Dosing")
    citrate_dose = sb.slider("Mg citrate dose (mg)", 100.0, 1000.0, DEFAULT_ORAL_DOSE_MG, 50.0)
    citrate_f = sb.slider("Mg citrate bioavailability", 0.10, 0.50, MAGNESIUM_CITRATE.bioavailability, 0.01)
    sb.markdown("<br>", unsafe_allow_html=True)
    oxide_dose = sb.slider("Mg oxide dose (mg)", 100.0, 1000.0, DEFAULT_ORAL_DOSE_MG, 50.0)

    sb.markdown("---")
    sb.header("2-Compartment Params")
    vc = sb.slider("Central V (L/kg)", 0.10, 0.40, REF.central_volume_l_per_kg, 0.01)
    vp = sb.slider("Peripheral V (L/kg)", 0.10, 0.60, REF.peripheral_volume_l_per_kg, 0.01)
    q = sb.slider("Intercompartmental Q (L/h/kg)", 0.02, 0.50, REF.intercompartmental_clearance_l_per_h_per_kg, 0.01)

    dosing = DosingRegimen(
        iv_dose_mg=iv_dose, infusion_duration_h=infusion_h,
        citrate_dose_mg=citrate_dose, oxide_dose_mg=oxide_dose,
    ).with_citrate_bioavailability(citrate_f)
    return Scenario(
        patient=PatientProfile(weight_kg=weight, half_life_h=half_life),
        dosing=dosing,
        distribution=TwoCompartmentReference(vc, vp, q),
    )