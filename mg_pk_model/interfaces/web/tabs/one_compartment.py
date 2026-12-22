from __future__ import annotations

import streamlit as st

from ....application.results import ModelComparison
from ....application.scenario import Scenario
from ....domain.reference_data import THERAPEUTIC_WINDOW as WINDOW
from ....domain.routes import ModelType, RouteKind
from ...plotting import one_compartment_figure
from ..components import metrics_table, note, page_intro, position_vs_window, show_figure

_ONE = ModelType.ONE_COMPARTMENT


def render(scenario: Scenario, comparison: ModelComparison) -> None:
    d = scenario.dosing
    page_intro(
        "Plasma magnesium after each route of administration, treating the body as one well-mixed pool.",
        "Driven by the sidebar: Patient, IV dosing and Oral dosing.",
    )

    labels = {
        RouteKind.IV_BOLUS: "IV bolus",
        RouteKind.IV_INFUSION: f"IV infusion ({d.infusion_duration_h:.1f} h)",
        RouteKind.ORAL_CITRATE: f"Oral citrate ({d.citrate_dose_mg:.0f} mg)",
        RouteKind.ORAL_OXIDE: f"Oral oxide ({d.oxide_dose_mg:.0f} mg)",
    }
    show_figure(lambda theme: one_compartment_figure(comparison, labels, theme))

    st.markdown("#### Key metrics")
    curve = lambda route: comparison.curve(_ONE, route).metrics  # noqa: E731
    metrics_table([
        (labels[RouteKind.IV_BOLUS], curve(RouteKind.IV_BOLUS)),
        (labels[RouteKind.IV_INFUSION], curve(RouteKind.IV_INFUSION)),
        (labels[RouteKind.ORAL_CITRATE], curve(RouteKind.ORAL_CITRATE)),
        (labels[RouteKind.ORAL_OXIDE], curve(RouteKind.ORAL_OXIDE)),
    ])

    bolus, infusion = curve(RouteKind.IV_BOLUS), curve(RouteKind.IV_INFUSION)
    citrate, oxide = curve(RouteKind.ORAL_CITRATE), curve(RouteKind.ORAL_OXIDE)
    note(
        "Reading this result",
        bullets=[
            f"<b>IV bolus</b> peaks immediately at <b>{bolus.cmax:.3f} mmol/L</b>, "
            f"{position_vs_window(bolus.cmax)} the therapeutic window ({WINDOW.low:.2f}\u2013{WINDOW.high:.2f} mmol/L).",
            f"<b>IV infusion</b> ({d.infusion_duration_h:.1f} h) peaks at <b>{infusion.cmax:.3f} mmol/L</b> "
            f"after {infusion.tmax:.1f} h. A longer infusion gives a lower, later peak.",
            f"<b>Oral citrate</b> peaks at <b>{citrate.cmax:.3f}</b> and <b>oral oxide</b> at <b>{oxide.cmax:.3f} mmol/L</b> "
            f"(bioavailability {d.citrate.bioavailability:.2f} and {d.oxide.bioavailability:.3f}). "
            "Oral peaks stay low because only part of the dose is absorbed.",
        ],
    )