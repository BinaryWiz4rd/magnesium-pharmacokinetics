"""Kidney function (eGFR) and its effect on magnesium clearance.

Magnesium leaves the body almost entirely through the kidneys, so systemic
clearance is tied to glomerular filtration.  The link used here is a deliberate
simplification: a fixed *renal share* of clearance scales in proportion to eGFR
and the remainder does not change.  It is a modelling assumption, not a fitted
literature relationship, and it is defined once here so it is easy to change.

At the reference eGFR the factor is exactly 1.0, so every result computed
without a kidney-function input is unchanged.
"""

from __future__ import annotations

from .validation import require_positive

# eGFR (mL/min/1.73 m^2) treated as "normal kidney function" by the model.
REFERENCE_EGFR_ML_MIN = 100.0

# Share of systemic magnesium clearance that follows eGFR (assumption).
RENAL_SHARE_OF_CLEARANCE = 0.90

# KDIGO categories: (lower bound of eGFR, label).  Highest first.
_KDIGO_STAGES: tuple[tuple[float, str], ...] = (
    (90.0, "G1 (normal or high)"),
    (60.0, "G2 (mildly decreased)"),
    (45.0, "G3a (mild to moderately decreased)"),
    (30.0, "G3b (moderately to severely decreased)"),
    (15.0, "G4 (severely decreased)"),
    (0.0, "G5 (kidney failure)"),
)


def clearance_factor(
    egfr_ml_min: float,
    reference_egfr: float = REFERENCE_EGFR_ML_MIN,
    renal_share: float = RENAL_SHARE_OF_CLEARANCE,
) -> float:
    """Multiplier on healthy clearance for a given eGFR (1.0 at the reference)."""
    require_positive("egfr_ml_min", egfr_ml_min)
    require_positive("reference_egfr", reference_egfr)
    if not 0.0 <= renal_share <= 1.0:
        raise ValueError(f"renal_share must be in [0, 1], got {renal_share!r}")
    return 1.0 - renal_share * (1.0 - egfr_ml_min / reference_egfr)


def kdigo_stage(egfr_ml_min: float) -> str:
    """KDIGO GFR category for an eGFR value."""
    for lower_bound, label in _KDIGO_STAGES:
        if egfr_ml_min >= lower_bound:
            return label
    return _KDIGO_STAGES[-1][1]
