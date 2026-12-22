"""reusable Streamlit widgets/fragments shared by the tabs"""

from __future__ import annotations

from typing import Iterable, Sequence

import streamlit as st

from ...domain.metrics import PKMetrics


def centered_heading(text: str, level: int = 3, *, break_before: bool = False) -> None:
    prefix = "<br>" if break_before else ""
    st.markdown(f"{prefix}<h{level} style='text-align:center;'>{text}</h{level}>", unsafe_allow_html=True)


def metric_columns(items: Sequence[tuple[str, PKMetrics]]) -> None:
    for col, (label, m) in zip(st.columns(len(items)), items):
        with col:
            st.markdown(f"#### **{label}**")
            st.write(f"**Cmax:** {m.cmax:.3f} mmol/L")
            st.write(f"**Tmax:** {m.tmax:.2f} h")
            st.write(f"**AUC:** {m.auc:.2f} mmol*h/L")


def info_box(css_class: str, title: str, title_color: str, *, bullets: Iterable[str] = (), paragraph: str = "") -> None:
    body = ""
    if bullets:
        body = '<ul style="margin-bottom: 0px;">' + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>"
    elif paragraph:
        body = f"<p>{paragraph}</p>"
    st.markdown(
        f'<div class="{css_class}"><h4 style="margin-top: 0px; color: {title_color} !important;">{title}</h4>{body}</div>',
        unsafe_allow_html=True,
    )