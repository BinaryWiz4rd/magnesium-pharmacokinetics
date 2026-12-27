"""Use case: Monte Carlo population simulation."""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from ...domain.metrics import summarize_population
from ...domain.models import CompartmentModel, OneCompartmentModel, TwoCompartmentModel
from ...domain.models.base import Times
from ...domain.population import (
    PopulationSpec,
    VariabilitySpec,
    VirtualPatient,
    sample_population,
)
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from ...domain.routes import ModelType, RouteKind
from ...domain.simulation import simulate
from ..results import PopulationResult
from ..scenario import Scenario, make_time_grid


@dataclass(frozen=True)
class PopulationRequest:
    scenario: Scenario
    model_type: ModelType
    route: RouteKind
    n_patients: int = 1000
    seed: int = 42
    variability: VariabilitySpec = VariabilitySpec()
    percentiles: tuple[int, ...] = (5, 50, 95)


def _model_for(patient: VirtualPatient, model_type: ModelType) -> CompartmentModel:
    if model_type is ModelType.ONE_COMPARTMENT:
        return OneCompartmentModel(patient.one_compartment_params())
    return TwoCompartmentModel(patient.two_compartment_params())


def run_population_simulation(
    request: PopulationRequest,
    time_h: Times | None = None,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> PopulationResult:
    if request.n_patients < 1:
        raise ValueError("n_patients must be >= 1")

    t = make_time_grid() if time_h is None else time_h
    scenario, route = request.scenario, request.route
    two_comp = request.model_type is ModelType.TWO_COMPARTMENT

    spec = PopulationSpec(
        mean_weight_kg=scenario.patient.weight_kg,
        mean_half_life_h=scenario.patient.effective_half_life_h,
        two_compartment=scenario.distribution,
        variability=request.variability,
    )
    population = sample_population(
        spec,
        request.n_patients,
        np.random.default_rng(request.seed),
        two_compartment=two_comp,
        formulation=scenario.dosing.formulation_for(route) if route.is_oral else None,
    )

    baseline = scenario.patient.baseline_mmol_l
    fixed_administration = None if route.is_oral else scenario.dosing.administration_for(route)
    curves = np.empty((len(population), len(t)))
    for i, patient in enumerate(population):
        administration = fixed_administration or scenario.dosing.administration_for(
            route,
            formulation=replace(
                scenario.dosing.formulation_for(route),
                bioavailability=patient.bioavailability,
                absorption_rate_per_h=patient.absorption_rate_per_h,
            ),
        )
        curves[i] = simulate(_model_for(patient, request.model_type), administration, t, baseline)

    return PopulationResult(
        model_type=request.model_type,
        route=route,
        n_patients=request.n_patients,
        time_h=t,
        curves=curves,
        percentiles={p: np.percentile(curves, p, axis=0) for p in request.percentiles},
        summary=summarize_population(t, curves, window),
    )