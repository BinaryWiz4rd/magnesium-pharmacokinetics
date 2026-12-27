from __future__ import annotations

import streamlit as st

from ....application.subjects import healthy_subject
from ....domain.routes import ModelType
from .. import state
from ..components import kidney_banner, page_header
from ..sections import HEALTHY
from ..sidebar import render_sidebar
from .dosing_views import repeated_dosing_view

_MODELS = [ModelType.TWO_COMPARTMENT, ModelType.ONE_COMPARTMENT]
_MODEL_NAMES = {ModelType.TWO_COMPARTMENT: "Two compartment", ModelType.ONE_COMPARTMENT: "One compartment"}


def render() -> None:
    scenario = render_sidebar()
    page_header(
        HEALTHY, "Repeated dosing",
        "Give the same dose again and again. Magnesium is cleared slowly, so each dose lands on top of what is left of the "
        "last one: the level climbs (accumulation) until intake and clearance balance (steady state).",
        "Doses come from the sidebar (IV dosing and Oral dosing). Here you choose the route, the spacing and how many doses.",
    )
    kidney_banner(scenario)
    picker, _ = st.columns([1, 3])
    with picker:
        model_type = state.select("rep_model", "Model", _MODELS, ModelType.TWO_COMPARTMENT, format_func=_MODEL_NAMES.get,
                              help="Two compartment adds tissue distribution; one compartment is the simplest.")
    repeated_dosing_view(healthy_subject(scenario, model_type), scenario.dosing, HEALTHY, key="rep")
