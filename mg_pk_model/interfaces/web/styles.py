from __future__ import annotations

from pathlib import Path

import streamlit as st

_CSS_PATH = Path(__file__).with_name("theme.css")


def inject_theme() -> None:
    st.markdown(f"<style>\n{_CSS_PATH.read_text(encoding='utf-8')}\n</style>", unsafe_allow_html=True)