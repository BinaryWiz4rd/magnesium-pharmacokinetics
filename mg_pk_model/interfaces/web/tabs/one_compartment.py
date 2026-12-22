from __future__ import annotations

import streamlit as st

from ....application.results import ModelComparison
from ....application.scenario import Scenario
from ....domain.reference_data import MAGNESIUM_OXIDE
from ....domain.routes import ModelType, RouteKind
from ...plotting import DASHBOARD_THEME, one_compartment_figure
from ..components import centered_heading, info_box, metric_columns

_ONE = ModelType.ONE_COMPARTMENT


def render(scenario: Scenario, comparison: ModelComparison) -> None:
    d = scenario.dosing
    centered_heading("1-Compartment Concentration-Time Profiles")

    labels = {
        RouteKind.IV_BOLUS: "IV bolus",
        RouteKind.IV_INFUSION: f"IV infusion ({d.infusion_duration_h:.1f} h)",
        RouteKind.ORAL_CITRATE: f"Oral citrate ({d.citrate_dose_mg:.0f} mg)",
        RouteKind.ORAL_OXIDE: f"Oral oxide ({d.oxide_dose_mg:.0f} mg)",
    }
    st.pyplot(one_compartment_figure(comparison, labels, DASHBOARD_THEME))

    centered_heading("Key Metrics", break_before=True)
    metric_columns([
        ("IV Bolus", comparison.curve(_ONE, RouteKind.IV_BOLUS).metrics),
        (f"IV Infusion ({d.infusion_duration_h:.1f} h)", comparison.curve(_ONE, RouteKind.IV_INFUSION).metrics),
        ("Mg Citrate", comparison.curve(_ONE, RouteKind.ORAL_CITRATE).metrics),
        ("Mg Oxide", comparison.curve(_ONE, RouteKind.ORAL_OXIDE).metrics),
    ])

    bolus_peak = comparison.curve(_ONE, RouteKind.IV_BOLUS).metrics.cmax
    info_box(
        "summary-box", "Clinical Analysis - 1-Compartment", "#0288D1",
        bullets=[
            f"<b>IV bolus</b> peaks instantly at <b>{bolus_peak:.3f} mmol/L</b>. If this exceeds the yellow band, transient hypermagnesemia is possible.",
            f"<b>IV infusion</b> ({d.infusion_duration_h:.1f} h) creates a smoother rise and gives the dose more time to distribute.",
            f"<b>Mg citrate</b> (F = {d.citrate.bioavailability:.2f}) produces a stronger oral response than <b>Mg oxide</b> (F = {MAGNESIUM_OXIDE.bioavailability}).",
        ],
    )