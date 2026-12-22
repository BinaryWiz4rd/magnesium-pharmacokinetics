"""Streamlit composition root"""

from __future__ import annotations

import streamlit as st

from ...application.use_cases import compare_models
from .sidebar import render_sidebar
from .styles import inject_theme, render_header
from .tabs import monte_carlo, one_compartment, renal_wasting, two_compartment


def main() -> None:
    st.set_page_config(page_title="Magnesium PK Simulation", layout="wide")
    inject_theme()
    render_header()

    scenario = render_sidebar()
    comparison = compare_models(scenario)

    tab_1c, tab_2c, tab_mc, tab_renal = st.tabs(
        ["1-Compartment", "2-Compartment", "Monte Carlo", "Genetic Renal Wasting Analysis"]
    )
    with tab_1c:
        one_compartment.render(scenario, comparison)
    with tab_2c:
        two_compartment.render(comparison)
    with tab_mc:
        monte_carlo.render(scenario)
    with tab_renal:
        renal_wasting.render(scenario)