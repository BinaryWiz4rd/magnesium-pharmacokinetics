from __future__ import annotations

import streamlit as st

from ....application.scenario import Scenario
from ....application.use_cases import simulate_renal_wasting
from ....domain.routes import RouteKind
from ...labels import ROUTE_LABELS
from ...plotting import DASHBOARD_THEME, renal_wasting_figure
from ..components import info_box

_ROUTES = [RouteKind.IV_INFUSION, RouteKind.IV_BOLUS, RouteKind.ORAL_CITRATE, RouteKind.ORAL_OXIDE]


def render(scenario: Scenario) -> None:
    st.header("Genetic Tubulopathies & Renal Magnesium Wasting")
    st.markdown(
        "This section explores how inherited tubulopathies can change magnesium pharmacokinetics.\n"
        "The model compares a healthy patient with Gitelman syndrome, Bartter syndrome type 4,\n"
        "EAST/SeSAME syndrome, and CNNM2-related renal magnesium wasting."
    )

    col1, col2 = st.columns(2)
    with col1:
        route = st.selectbox("Administration route", _ROUTES, format_func=ROUTE_LABELS.get, key="renal_route")
        dose = st.slider("Elemental magnesium dose (mg)", 100, 1000, 300, 50, key="renal_dose")
    with col2:
        weight = st.slider("Patient weight (kg)", 40, 120, int(scenario.patient.weight_kg), key="renal_weight")
        duration = st.slider(
            "IV infusion duration (h)", 1, 12,
            max(1, int(round(scenario.dosing.infusion_duration_h))), key="renal_infusion_duration",
        )

    result = simulate_renal_wasting(route, float(dose), float(weight), float(duration))
    title = f"Dynamic Profiling: {ROUTE_LABELS[route]} ({dose} mg elemental Mg)"
    st.pyplot(renal_wasting_figure(result, title, DASHBOARD_THEME))

    info_box(
        "summary-box", "Clinical Interpretation", "#0288D1",
        paragraph=(
            "Patients with genetic renal magnesium wasting return toward their lower disease-specific baseline "
            "faster than the healthy comparison curve. In this simulation, oral magnesium oxide has the weakest "
            "effect because its assumed bioavailability is only about 5.5%."
        ),
    )