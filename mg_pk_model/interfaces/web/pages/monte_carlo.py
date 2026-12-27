from __future__ import annotations

import streamlit as st

from ....application.results import PopulationResult
from ....application.scenario import Scenario
from ....application.use_cases import PopulationRequest
from ..cached import run_population_simulation
from ....domain.population import VariabilitySpec
from ....domain.reference_data import THERAPEUTIC_WINDOW as WINDOW
from ....domain.routes import ModelType, RouteKind
from ...labels import scenario_label
from ..charts import population_chart
from ..components import kidney_banner, note, page_header, show_chart
from ..sections import POPULATION
from ..sidebar import render_sidebar

_ONE, _TWO = ModelType.ONE_COMPARTMENT, ModelType.TWO_COMPARTMENT
_ROUTES = [
    (_ONE, RouteKind.IV_INFUSION), (_ONE, RouteKind.IV_BOLUS),
    (_ONE, RouteKind.ORAL_CITRATE), (_ONE, RouteKind.ORAL_OXIDE),
    (_TWO, RouteKind.IV_BOLUS), (_TWO, RouteKind.IV_INFUSION),
    (_TWO, RouteKind.ORAL_CITRATE), (_TWO, RouteKind.ORAL_OXIDE),
]
_STATE_KEY = "mc_run"  # (PopulationRequest, PopulationResult) of the last executed run


def render() -> None:
    scenario = render_sidebar()
    page_header(
        POPULATION, "Monte Carlo population",
        "Real people differ. Here each of hundreds of virtual healthy adults gets their own weight, half-life, volumes and absorption, "
        "drawn at random around the typical values, and the same dose is simulated in all of them.",
        "The <b>typical person and doses</b> come from the sidebar; the <b>spread between people</b> is set on the left of this page.",
    )
    kidney_banner(scenario)

    left, right = st.columns([1, 2], gap="large")
    with left:
        request = _render_settings(scenario)
        run_clicked = st.button("Run simulation", type="primary", use_container_width=True)

    with right:
        if run_clicked or _STATE_KEY not in st.session_state:
            with st.spinner(f"Running {request.n_patients} simulations..."):
                st.session_state[_STATE_KEY] = (request, run_population_simulation(request))
        shown_request, result = st.session_state[_STATE_KEY]
        if shown_request != request:
            st.info("Settings changed since the last run. Select **Run simulation** to refresh.")
        _render_result(result)

    note(
        "Reading this result",
        bullets=[
            "The <b>green band</b> holds the middle 90% of simulated patients at each time; the solid line is the median and the faint lines are a sample of individual patients.",
            f"<b>Time in window</b> is the share of all patients and time points between {WINDOW.low:.2f} and {WINDOW.high:.2f} mmol/L.",
            "Raise a variability (CV) slider to model a more diverse population; the band widens.",
            "Every virtual person here is healthy. For inherited kidney conditions use the Kidney disease pages.",
        ],
        section=POPULATION,
    )


def _render_settings(scenario: Scenario) -> PopulationRequest:
    st.markdown("#### Simulation")
    model_type, route = st.selectbox(
        "Route / model", options=_ROUTES, index=0, format_func=lambda mr: scenario_label(*mr),
        help="Which administration route and structural model to simulate.",
    )
    n = st.slider("Number of simulations", 100, 2000, 500, 100,
                  help="More patients give smoother percentiles but take longer.")
    seed = int(st.number_input("Random seed", 0, 9999, 42, 1,
                               help="The same seed always produces the same virtual patients."))

    defaults = VariabilitySpec()
    with st.expander("Variability between patients (CV)", expanded=True):
        cv_weight = st.slider("Body weight CV", 0.05, 0.40, defaults.body_weight, 0.01)
        cv_half_life = st.slider("Half-life CV", 0.10, 0.60, defaults.half_life, 0.01)
        if model_type is _ONE:
            cv_volume = st.slider("Vd CV", 0.05, 0.40, defaults.total_volume, 0.01)
        else:
            cv_volume = defaults.total_volume
            st.caption("Two-compartment volumes vary through Vc, Vp and Q (CV fixed at 0.20, 0.20 and 0.30).")
        cv_f, cv_ka = defaults.bioavailability, defaults.absorption_rate
        if route.is_oral:
            cv_f = st.slider("Bioavailability CV", 0.05, 0.50, cv_f, 0.01)
            cv_ka = st.slider("Absorption rate (ka) CV", 0.05, 0.50, cv_ka, 0.01)

    return PopulationRequest(
        scenario=scenario, model_type=model_type, route=route, n_patients=n, seed=seed,
        variability=VariabilitySpec(
            body_weight=cv_weight, half_life=cv_half_life, total_volume=cv_volume,
            bioavailability=cv_f, absorption_rate=cv_ka,
        ),
    )


def _render_result(result: PopulationResult) -> None:
    title = f"{scenario_label(result.model_type, result.route)}, {result.n_patients} virtual patients"
    show_chart(population_chart(result, title))

    s = result.summary
    c1, c2 = st.columns(2)
    c1.metric("Median Cmax", f"{s.median_cmax:.3f} mmol/L", help="Peak concentration of the typical (median) patient.")
    c2.metric("Cmax, 90% range", f"{s.cmax_p5:.3f} \u2013 {s.cmax_p95:.3f}", help="5th to 95th percentile of individual peaks.")
    c3, c4 = st.columns(2)
    c3.metric("Median AUC", f"{s.median_auc:.1f} mmol\u00b7h/L", help="Total exposure over 48 h for the median patient.")
    c4.metric("Time in window", f"{s.percent_in_window:.1f}%", help="Share of patients and time points inside the therapeutic window.")