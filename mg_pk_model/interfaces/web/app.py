"""Streamlit composition root"""

from __future__ import annotations

import streamlit as st

from .navigation import build_navigation
from .styles import inject_theme


def main() -> None:
    st.set_page_config(
        page_title="Magnesium PK simulator", page_icon=":material/science:", layout="wide", initial_sidebar_state="expanded"
    )
    inject_theme()
    build_navigation().run()
    st.caption("Educational model. Not for diagnosis, treatment or dosing decisions.")