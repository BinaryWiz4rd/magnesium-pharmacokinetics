"""reusable Streamlit fragments shared by the tabs"""

from __future__ import annotations

from typing import Iterable, Sequence

import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from ...domain.metrics import PKMetrics
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from .charts import PLOT_CONFIG


def page_intro(lede: str, scope: str | None = None) -> None:
    st.markdown(f'<p class="tab-lede">{lede}</p>', unsafe_allow_html=True)
    if scope:
        st.markdown(f'<p class="tab-scope">{scope}</p>', unsafe_allow_html=True)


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


def note(title: str, *, bullets: Iterable[str] = (), paragraph: str = "") -> None:
    bullets = list(bullets)
    body = ""
    if bullets:
        body = "<ul>" + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>"
    elif paragraph:
        body = f"<p>{paragraph}</p>"
    st.markdown(
        f'<div class="note"><p class="note-title">{title}</p>{body}</div>',
        unsafe_allow_html=True,
    )


def position_vs_window(concentration: float, window: TherapeuticWindow = THERAPEUTIC_WINDOW) -> str:
    if concentration > window.high:
        return "above"
    return "within" if concentration >= window.low else "below"