"""Use case: compare healthy vs inherited renal-wasting profiles."""

from __future__ import annotations

from typing import Sequence

from ...domain.kidney import REFERENCE_EGFR_ML_MIN, clearance_factor
from ...domain.metrics import compute_metrics
from ...domain.models.base import Times
from ...domain.renal import RENAL_CONDITIONS, RenalCondition
from ...domain.routes import RouteKind
from ...domain.simulation import simulate
from ..results import ConcentrationCurve, RenalProfile, RenalWastingResult
from ..scenario import DosingRegimen, make_time_grid

# The renal analysis uses a finer 0.1 h grid than the other tabs.
_RENAL_GRID_POINTS = 481


def simulate_renal_wasting(
    route: RouteKind,
    dose_mg: float,
    weight_kg: float,
    infusion_duration_h: float,
    egfr_ml_min: float = REFERENCE_EGFR_ML_MIN,
    conditions: Sequence[RenalCondition] = RENAL_CONDITIONS,
    time_h: Times | None = None,
) -> RenalWastingResult:
    t = make_time_grid(points=_RENAL_GRID_POINTS) if time_h is None else time_h

    # Same dose for every route: reuse the regimen's route -> administration mapping.
    dosing = DosingRegimen.uniform(dose_mg, infusion_duration_h)
    administration = dosing.administration_for(route)

    kidney_scale = clearance_factor(egfr_ml_min)
    profiles = []
    for condition in conditions:
        model = condition.two_compartment_model(weight_kg, clearance_scale=kidney_scale)
        c = simulate(model, administration, t, condition.baseline_mmol_l)
        profiles.append(RenalProfile(condition, ConcentrationCurve(t, c, compute_metrics(t, c))))
    return RenalWastingResult(route=route, dose_mg=dose_mg, profiles=tuple(profiles))