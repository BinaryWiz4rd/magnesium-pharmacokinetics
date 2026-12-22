"""Use case: simulate every route under the 1- and 2-compartment models."""

from __future__ import annotations

from ...domain.metrics import compute_metrics
from ...domain.models.base import Times
from ...domain.routes import ModelType, RouteKind
from ...domain.simulation import simulate
from ..factories import build_one_compartment, build_two_compartment
from ..results import ConcentrationCurve, ModelComparison
from ..scenario import Scenario, make_time_grid


def compare_models(scenario: Scenario, time_h: Times | None = None) -> ModelComparison:
    t = make_time_grid() if time_h is None else time_h
    one, two = build_one_compartment(scenario), build_two_compartment(scenario)
    baseline = scenario.patient.baseline_mmol_l

    curves: dict[tuple[ModelType, RouteKind], ConcentrationCurve] = {}
    for model_type, model in ((ModelType.ONE_COMPARTMENT, one), (ModelType.TWO_COMPARTMENT, two)):
        for route in RouteKind:
            c = simulate(model, scenario.dosing.administration_for(route), t, baseline)
            curves[(model_type, route)] = ConcentrationCurve(t, c, compute_metrics(t, c))

    return ModelComparison(
        time_h=t,
        curves=curves,
        one_compartment=one.params,
        two_compartment=two.params,
        hybrid=two.params.hybrid_constants(),
    )