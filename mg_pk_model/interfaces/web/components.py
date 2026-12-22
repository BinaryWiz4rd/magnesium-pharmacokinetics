"""reusable Streamlit fragments shared by the tabs."""

from __future__ import annotations

from typing import Callable, Iterable, Sequence

import pandas as pd
import streamlit as st
from matplotlib.figure import Figure

from ...domain.metrics import PKMetrics
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from ..plotting import DASHBOARD_THEME, PlotTheme, theme_context


def page_intro(lede: str, scope: str | None = None) -> None:
    """What this view answers, and which inputs drive it."""
    st.markdown(f'<p class="tab-lede">{lede}</p>', unsafe_allow_html=True)
    if scope:
        st.markdown(f'<p class="tab-scope">{scope}</p>', unsafe_allow_html=True)


def show_figure(build: Callable[[PlotTheme], Figure], theme: PlotTheme = DASHBOARD_THEME) -> None:
    """Build a figure with the dashboard theme and draw it with the theme's fonts applied."""
    with theme_context(theme):
        st.pyplot(build(theme))


def metrics_table(rows: Sequence[tuple[str, PKMetrics]], *, index_name: str = "Route") -> None:
    """Cmax / Tmax / AUC for several scenarios in one comparable table."""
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
    """'above', 'within' or 'below' the therapeutic window, as words for a sentence."""
    if concentration > window.high:
        return "above"
    return "within" if concentration >= window.low else "below"