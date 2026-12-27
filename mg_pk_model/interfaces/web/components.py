"""reusable Streamlit fragments shared by the pages"""

from __future__ import annotations

from typing import Iterable, Sequence

import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from ...application.scenario import Scenario
from ...domain.kidney import REFERENCE_EGFR_ML_MIN, kdigo_stage
from ...domain.metrics import PKMetrics
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from .charts import PLOT_CONFIG
from .sections import Section


def page_header(section: Section, title: str, lede: str, scope: str | None = None) -> None:
    """Section label, page title, what the page answers, and which inputs drive it."""
    scope_html = f'<p class="tab-scope">{scope}</p>' if scope else ""
    st.markdown(
        f'<div class="page-head" style="--accent: {section.accent}">'
        f'<span class="pill"><span class="dot"></span>{section.title}</span>'
        f'<h1 class="page-title">{title}</h1>'
        f'<p class="page-lede">{lede}</p>{scope_html}</div>',
        unsafe_allow_html=True,
    )


def show_chart(fig: go.Figure) -> None:
    try:
        st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
    except TypeError:   # Streamlit < 1.49 has no `width` argument
        st.plotly_chart(fig, use_container_width=True, config=PLOT_CONFIG)
    st.caption("Hover for exact values. Drag to zoom, double-click to reset. Click a legend entry to hide a series.")


def metrics_table(rows: Sequence[tuple[str, PKMetrics]], *, index_name: str = "Route") -> None:
    data_table(
        {
            "Cmax (mmol/L)": [f"{m.cmax:.3f}" for _, m in rows],
            "Tmax (h)": [f"{m.tmax:.2f}" for _, m in rows],
            "AUC (mmol\u00b7h/L)": [f"{m.auc:.2f}" for _, m in rows],
        },
        index=[label for label, _ in rows],
        index_name=index_name,
    )


def data_table(columns: dict[str, list[str]], *, index: list[str], index_name: str) -> None:
    frame = pd.DataFrame(columns, index=pd.Index(index, name=index_name))
    st.table(frame)


def note(
    title: str, *, bullets: Iterable[str] = (), paragraph: str = "", section: Section | None = None, tone: str = ""
) -> None:
    """The one callout style. ``tone`` is "", "ok" or "warn"; ``section`` tints the rule."""
    bullets = list(bullets)
    body = ""
    if bullets:
        body = "<ul>" + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>"
    elif paragraph:
        body = f"<p>{paragraph}</p>"
    style = f' style="--accent: {section.accent}"' if section else ""
    st.markdown(
        f'<div class="note {tone}"{style}><p class="note-title">{title}</p>{body}</div>',
        unsafe_allow_html=True,
    )


def kidney_banner(scenario: Scenario) -> None:
    """Say plainly when reduced kidney function is changing the numbers on a page."""
    p = scenario.patient
    if abs(p.egfr_ml_min - REFERENCE_EGFR_ML_MIN) < 1e-9:
        return
    st.info(
        f"Kidney function applied: eGFR {p.egfr_ml_min:.0f} mL/min/1.73 m\u00b2, {kdigo_stage(p.egfr_ml_min)}. "
        f"Clearance is x{p.clearance_factor:.2f}, so the half-life is {p.effective_half_life_h:.0f} h "
        f"instead of {p.half_life_h:.0f} h. Change it in the sidebar.",
        icon=":material/nephrology:",
    )


def position_vs_window(concentration: float, window: TherapeuticWindow = THERAPEUTIC_WINDOW) -> str:
    if concentration > window.high:
        return "above"
    return "within" if concentration >= window.low else "below"