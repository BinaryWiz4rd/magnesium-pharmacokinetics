from __future__ import annotations

import streamlit as st

from ....application.use_cases import compare_models
from ....domain.reference_data import THERAPEUTIC_WINDOW as WINDOW
from ....domain.routes import ModelType, RouteKind
from ..charts import one_compartment_chart
from ..components import kidney_banner, metrics_table, note, page_header, position_vs_window, show_chart
from ..sections import HEALTHY
from ..sidebar import render_sidebar

_ONE = ModelType.ONE_COMPARTMENT


def render() -> None:
    scenario = render_sidebar()
    comparison = compare_models(scenario)
    d = scenario.dosing
    page_header(
        HEALTHY, "One compartment",
        "Plasma magnesium after each route of administration, treating the body as one well-mixed pool.",
        "Driven by the sidebar: Person, Kidney function, IV dosing and Oral dosing.",
    )
    kidney_banner(scenario)

    labels = {
        RouteKind.IV_BOLUS: "IV bolus",
        RouteKind.IV_INFUSION: f"IV infusion ({d.infusion_duration_h:.1f} h)",
        RouteKind.ORAL_CITRATE: f"Oral citrate ({d.citrate_dose_mg:.0f} mg)",
        RouteKind.ORAL_OXIDE: f"Oral oxide ({d.oxide_dose_mg:.0f} mg)",
    }
    show_chart(one_compartment_chart(comparison, labels))

    st.markdown("#### Key metrics")
    curve = lambda route: comparison.curve(_ONE, route).metrics  # noqa: E731
    metrics_table([(labels[r], curve(r)) for r in RouteKind])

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
        section=HEALTHY,
    )
