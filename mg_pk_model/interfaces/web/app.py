"""Streamlit composition root"""

from __future__ import annotations

import streamlit as st

from ...application.use_cases import compare_models
from .sidebar import render_sidebar
from .styles import inject_theme, render_header
from .tabs import guide, monte_carlo, one_compartment, renal_wasting, two_compartment


def main() -> None:
    st.set_page_config(
        page_title="Magnesium PK simulator", layout="wide", initial_sidebar_state="auto"
    )
    inject_theme()
    render_header()

    scenario = render_sidebar()
    comparison = compare_models(scenario)

    tab_guide, tab_1c, tab_2c, tab_mc, tab_renal = st.tabs(
        ["Guide", "One compartment", "Two compartment", "Population", "Renal wasting"]
    )
    with tab_guide:
        guide.render()
    with tab_1c:
        one_compartment.render(scenario, comparison)
    with tab_2c:
        two_compartment.render(comparison)
    with tab_mc:
        monte_carlo.render(scenario)
    with tab_renal:
        renal_wasting.render(scenario)