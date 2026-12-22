from __future__ import annotations

from pathlib import Path

import streamlit as st

_CSS_PATH = Path(__file__).with_name("theme.css")


def inject_theme() -> None:
    st.markdown(f"<style>\n{_CSS_PATH.read_text(encoding='utf-8')}\n</style>", unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        '<h1 class="page-title">Magnesium PK simulator</h1>'
        '<p class="page-lede">See how a magnesium dose changes plasma magnesium over 48 hours, '
        "and how that differs between people. Educational model, not for clinical decisions.</p>",
        unsafe_allow_html=True,
    )