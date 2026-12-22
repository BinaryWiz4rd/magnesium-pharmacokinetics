from __future__ import annotations

from pathlib import Path

import streamlit as st

_CSS_PATH = Path(__file__).with_name("theme.css")


def inject_theme() -> None:
    st.markdown(f"<style>\n{_CSS_PATH.read_text(encoding='utf-8')}\n</style>", unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        """
<div class="title-box">
    <h1 style="color: #FFFFFF !important; margin-bottom: 0px; font-size: 2.5em;">Magnesium PK Simulator</h1>
    <p style="color: #8D6E63 !important; font-size: 1.1em; margin-top: 5px;">
        1-Compartment | 2-Compartment | Monte Carlo | Genetic Renal Wasting
    </p>
</div>
""",
        unsafe_allow_html=True,
    )