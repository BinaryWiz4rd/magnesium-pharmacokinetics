from __future__ import annotations

import streamlit as st

from ....application.results import ModelComparison
from ....domain.routes import ModelType, RouteKind
from ...plotting import DASHBOARD_THEME, model_comparison_figure
from ..components import centered_heading, info_box, metric_columns

_ONE, _TWO = ModelType.ONE_COMPARTMENT, ModelType.TWO_COMPARTMENT


def render(comparison: ModelComparison) -> None:
    h = comparison.hybrid
    centered_heading("2-Compartment Concentration-Time Profiles")

    c1, c2, c3 = st.columns(3)
    c1.metric("Alpha distribution rate", f"{h.alpha:.4f} h^-1")
    c2.metric("Beta elimination rate", f"{h.beta:.4f} h^-1")
    c3.metric("Beta-phase half-life", f"{comparison.beta_half_life_h:.1f} h")

    st.markdown("<br>", unsafe_allow_html=True)
    st.pyplot(model_comparison_figure(comparison, DASHBOARD_THEME))

    centered_heading("2-Compartment Metrics", break_before=True)
    metric_columns([
        ("IV Bolus (2C)", comparison.curve(_TWO, RouteKind.IV_BOLUS).metrics),
        ("IV Infusion (2C)", comparison.curve(_TWO, RouteKind.IV_INFUSION).metrics),
        ("Citrate (2C)", comparison.curve(_TWO, RouteKind.ORAL_CITRATE).metrics),
        ("Oxide (2C)", comparison.curve(_TWO, RouteKind.ORAL_OXIDE).metrics),
    ])

    peak_1c = comparison.curve(_ONE, RouteKind.IV_BOLUS).metrics.cmax
    peak_2c = comparison.curve(_TWO, RouteKind.IV_BOLUS).metrics.cmax
    info_box(
        "summary-box", "Clinical Analysis - 2-Compartment", "#0288D1",
        bullets=[
            "<b>Biphasic decline:</b> alpha captures rapid redistribution into peripheral tissue, while beta reflects slower elimination.",
            f"<b>IV bolus peak</b> rises from <b>{peak_1c:.3f}</b> (1C) to <b>{peak_2c:.3f} mmol/L</b> (2C), because the initial central volume is smaller.",
            "<b>Adjust Vc, Vp, and Q</b> in the sidebar to explore how distribution changes the curve shape.",
        ],
    )