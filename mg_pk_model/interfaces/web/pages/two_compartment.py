from __future__ import annotations

import streamlit as st

from ....application.use_cases import compare_models
from ....domain.routes import ModelType, RouteKind
from ..charts import model_comparison_chart
from ..components import data_table, kidney_banner, note, page_header, show_chart
from ..sections import HEALTHY
from ..sidebar import render_sidebar

_ONE, _TWO = ModelType.ONE_COMPARTMENT, ModelType.TWO_COMPARTMENT


def render() -> None:
    scenario = render_sidebar()
    comparison = compare_models(scenario)
    h = comparison.hybrid
    page_header(
        HEALTHY, "Two compartment",
        "The same doses with a second, peripheral compartment. Colour shows the route; dashed lines are the one-compartment model, "
        "solid lines the two-compartment model.",
        "Driven by the sidebar: Person, Kidney function, dosing and Distribution (Vc, Vp, Q).",
    )
    kidney_banner(scenario)

    c1, c2, c3 = st.columns(3)
    c1.metric("Alpha (distribution rate)", f"{h.alpha:.4f} h\u207b\u00b9",
              help="Fast phase: magnesium moving from the central into the peripheral compartment.")
    c2.metric("Beta (elimination rate)", f"{h.beta:.4f} h\u207b\u00b9",
              help="Slow terminal phase: removal from the body.")
    c3.metric("Beta-phase half-life", f"{comparison.beta_half_life_h:.1f} h",
              help="ln 2 divided by beta.")

    show_chart(model_comparison_chart(comparison))

    st.markdown("#### Key metrics")
    rows = (
        ("IV bolus", RouteKind.IV_BOLUS),
        ("IV infusion", RouteKind.IV_INFUSION),
        ("Oral citrate", RouteKind.ORAL_CITRATE),
        ("Oral oxide", RouteKind.ORAL_OXIDE),
    )
    two = {r: comparison.curve(_TWO, r).metrics for _, r in rows}
    one = {r: comparison.curve(_ONE, r).metrics for _, r in rows}
    data_table(
        {
            "Cmax, 2C (mmol/L)": [f"{two[r].cmax:.3f}" for _, r in rows],
            "Cmax, 1C (mmol/L)": [f"{one[r].cmax:.3f}" for _, r in rows],
            "Tmax, 2C (h)": [f"{two[r].tmax:.2f}" for _, r in rows],
            "AUC, 2C (mmol\u00b7h/L)": [f"{two[r].auc:.2f}" for _, r in rows],
        },
        index=[label for label, _ in rows],
        index_name="Route",
    )

    peak_1c, peak_2c = one[RouteKind.IV_BOLUS].cmax, two[RouteKind.IV_BOLUS].cmax
    direction = "rises" if peak_2c > peak_1c else "falls"
    note(
        "Reading this result",
        bullets=[
            "<b>Biphasic decline:</b> alpha is the rapid redistribution into peripheral tissue; beta is the slower elimination.",
            f"<b>IV bolus peak</b> {direction} from <b>{peak_1c:.3f}</b> (1C) to <b>{peak_2c:.3f} mmol/L</b> (2C), "
            "because the dose first enters the smaller central volume.",
            "<b>Total exposure (AUC) is similar</b> in both models because they share one clearance; the difference is mostly the shape of the curve.",
            "Change Vc, Vp or Q in the sidebar to see how distribution reshapes the curve.",
        ],
        section=HEALTHY,
    )
