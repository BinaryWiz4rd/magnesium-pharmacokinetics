"""Cached versions of the use cases, for the Streamlit pages.

Every interaction reruns the page script, so a slider nudge would otherwise recompute
curves that have not changed.  The use cases are pure functions of frozen, picklable
inputs, which is exactly what ``st.cache_data`` needs: equal inputs give a cache hit
even when they are new objects.

``max_entries`` bounds memory.  A population result holds hundreds of curves, so it
gets a much smaller budget than the single-curve results.
"""

from __future__ import annotations

import streamlit as st

from ...application.use_cases import (
    compare_models as _compare_models,
    plan_hold_window as _plan_hold_window,
    plan_steady_state as _plan_steady_state,
    run_population_simulation as _run_population_simulation,
    simulate_renal_wasting as _simulate_renal_wasting,
    simulate_repeated_dosing as _simulate_repeated_dosing,
)

_SMALL = dict(max_entries=128, show_spinner=False)
_POPULATION = dict(max_entries=12, show_spinner=False)   # n_patients x time points of floats each

compare_models = st.cache_data(**_SMALL)(_compare_models)
simulate_renal_wasting = st.cache_data(**_SMALL)(_simulate_renal_wasting)
simulate_repeated_dosing = st.cache_data(**_SMALL)(_simulate_repeated_dosing)
plan_hold_window = st.cache_data(**_SMALL)(_plan_hold_window)
plan_steady_state = st.cache_data(**_SMALL)(_plan_steady_state)
run_population_simulation = st.cache_data(**_POPULATION)(_run_population_simulation)
