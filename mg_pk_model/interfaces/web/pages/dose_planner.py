from __future__ import annotations

import streamlit as st

from ....application.subjects import healthy_subject
from ....domain.routes import ModelType
from .. import state
from ..components import kidney_banner, page_header
from ..sections import HEALTHY
from ..sidebar import render_sidebar
from .dosing_views import dose_planner_view

_MODELS = [ModelType.TWO_COMPARTMENT, ModelType.ONE_COMPARTMENT]
_MODEL_NAMES = {ModelType.TWO_COMPARTMENT: "Two compartment", ModelType.ONE_COMPARTMENT: "One compartment"}


def render() -> None:
    scenario = render_sidebar()
    page_header(
        HEALTHY, "Dose planner",
        "The simulator run backwards: instead of choosing a dose and seeing the curve, choose where the curve must stay "
        "and get the dose (or infusion rate) that does it.",
        "Uses the person from the sidebar. The dose sliders do not apply here, because the dose is the answer.",
    )
    kidney_banner(scenario)
    picker, _ = st.columns([1, 3])
    with picker:
        model_type = state.select("plan_model", "Model", _MODELS, ModelType.TWO_COMPARTMENT, format_func=_MODEL_NAMES.get)
    dose_planner_view(healthy_subject(scenario, model_type), scenario.dosing, HEALTHY, key="plan")
