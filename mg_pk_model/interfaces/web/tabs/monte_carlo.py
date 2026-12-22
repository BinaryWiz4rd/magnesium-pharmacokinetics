from __future__ import annotations

import streamlit as st

from ....application.results import PopulationResult
from ....application.scenario import Scenario
from ....application.use_cases import PopulationRequest, run_population_simulation
from ....domain.population import VariabilitySpec
from ....domain.reference_data import THERAPEUTIC_WINDOW as WINDOW
from ....domain.routes import ModelType, RouteKind
from ...labels import scenario_label
from ...plotting import DASHBOARD_THEME, population_figure
from ..components import centered_heading, info_box

_ONE, _TWO = ModelType.ONE_COMPARTMENT, ModelType.TWO_COMPARTMENT
_ROUTES = [
    (_ONE, RouteKind.IV_INFUSION), (_ONE, RouteKind.IV_BOLUS),
    (_ONE, RouteKind.ORAL_CITRATE), (_ONE, RouteKind.ORAL_OXIDE),
    (_TWO, RouteKind.IV_BOLUS), (_TWO, RouteKind.IV_INFUSION),
    (_TWO, RouteKind.ORAL_CITRATE), (_TWO, RouteKind.ORAL_OXIDE),
]
_STATE_KEY = "mc_run"  # (PopulationRequest, PopulationResult) of the last executed run


def render(scenario: Scenario) -> None:
    centered_heading("Monte Carlo Population Variability")
    st.markdown(
        "Simulates a virtual patient population by sampling PK parameters from log-normal distributions.\n"
        "The shaded band shows the 5th-95th percentile concentration range; the solid line is the population median."
    )

    left, right = st.columns([1, 2])
    with left:
        request = _render_settings(scenario)
        run_clicked = st.button("Run simulation", type="primary")

    with right:
        if run_clicked or _STATE_KEY not in st.session_state:
            with st.spinner(f"Running {request.n_patients} simulations..."):
                st.session_state[_STATE_KEY] = (request, run_population_simulation(request))
        shown_request, result = st.session_state[_STATE_KEY]
        if shown_request != request:
            st.info("Settings changed since the last run - click **Run simulation** to refresh.")
        _render_result(result)

    info_box(
        "mc-box", "Monte Carlo Results", "#7B1FA2",
        bullets=[
            "The <b>shaded band</b> captures 90% of the simulated population.",
            f"<b>% Time in Window</b> estimates how often the simulated profiles fall within {WINDOW.low}-{WINDOW.high} mmol/L.",
            "Increase CV sliders to model a more variable population.",
        ],
    )


def _render_settings(scenario: Scenario) -> PopulationRequest:
    st.markdown("#### Simulation Settings")
    model_type, route = st.selectbox(
        "Route / model", options=_ROUTES, index=0, format_func=lambda mr: scenario_label(*mr)
    )
    n = st.slider("Number of simulations", 100, 2000, 500, 100)
    seed = int(st.number_input("Random seed", 0, 9999, 42, 1))

    defaults = VariabilitySpec()
    st.markdown("#### Inter-Individual Variability (CV)")
    cv_weight = st.slider("Body weight CV", 0.05, 0.40, defaults.body_weight, 0.01)
    cv_half_life = st.slider("Half-life CV", 0.10, 0.60, defaults.half_life, 0.01)
    if model_type is _ONE:
        cv_volume = st.slider("Vd CV", 0.05, 0.40, defaults.total_volume, 0.01)
    else:
        cv_volume = defaults.total_volume
        st.caption("2-compartment volumes vary via Vc / Vp / Q CVs (fixed at 0.20 / 0.20 / 0.30).")
    cv_f, cv_ka = defaults.bioavailability, defaults.absorption_rate
    if route.is_oral:
        cv_f = st.slider("Bioavailability CV", 0.05, 0.50, cv_f, 0.01)
        cv_ka = st.slider("ka CV", 0.05, 0.50, cv_ka, 0.01)

    return PopulationRequest(
        scenario=scenario, model_type=model_type, route=route, n_patients=n, seed=seed,
        variability=VariabilitySpec(
            body_weight=cv_weight, half_life=cv_half_life, total_volume=cv_volume,
            bioavailability=cv_f, absorption_rate=cv_ka,
        ),
    )


def _render_result(result: PopulationResult) -> None:
    title = f"Monte Carlo | n = {result.n_patients} | {scenario_label(result.model_type, result.route)}"
    st.pyplot(population_figure(result, title, DASHBOARD_THEME))

    s = result.summary
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Median Cmax", f"{s.median_cmax:.3f} mmol/L")
    c2.metric("Cmax 90% CI", f"{s.cmax_p5:.3f} - {s.cmax_p95:.3f}")
    c3.metric("Median AUC", f"{s.median_auc:.1f} mmol*h/L")
    c4.metric("% Time in window", f"{s.percent_in_window:.1f}%")