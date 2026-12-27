"""Widgets whose value survives moving to another page.

Streamlit forgets a widget's value when it is not drawn on a run, which is what
happens to the sidebar sliders when you visit a page that does not use them.
These helpers keep the last value in ``st.session_state`` under our own key and
feed it back as the widget's starting value.
"""

from __future__ import annotations

from typing import Any, Callable, Sequence

import streamlit as st

_STORE = "_persisted_values"
_PREFIX = "w_"


def _store() -> dict[str, Any]:
    return st.session_state.setdefault(_STORE, {})


def get(name: str, default: Any) -> Any:
    return _store().get(name, default)


def slider(name: str, label: str, low, high, default, step, **kwargs):
    def remember() -> None:
        _store()[name] = st.session_state[_PREFIX + name]

    return st.slider(
        label, low, high, _clamp(get(name, default), low, high), step,
        key=_PREFIX + name, on_change=remember, **kwargs,
    )


def select(name: str, label: str, options: Sequence, default=None, *, format_func: Callable = str, **kwargs):
    options = list(options)

    def remember() -> None:
        _store()[name] = st.session_state[_PREFIX + name]

    current = get(name, default if default is not None else options[0])
    index = options.index(current) if current in options else 0
    return st.selectbox(
        label, options, index=index, format_func=format_func,
        key=_PREFIX + name, on_change=remember, **kwargs,
    )


def reset(defaults: dict[str, Any]) -> None:
    """Set the stored values to ``defaults`` and drop the live widget values so they re-read them."""
    _store().update(defaults)
    for name in defaults:
        st.session_state.pop(_PREFIX + name, None)


def _clamp(value, low, high):
    return min(max(value, low), high)
