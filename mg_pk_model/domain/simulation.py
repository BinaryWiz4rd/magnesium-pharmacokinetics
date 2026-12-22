"""domain service: baseline + model response for any administration"""

from __future__ import annotations

from .administration import Administration, IVBolus, IVInfusion, OralDose
from .models import CompartmentModel
from .models.base import Concentration, Times


def simulate(
    model: CompartmentModel,
    administration: Administration,
    t: Times,
    baseline_mmol_l: float,
) -> Concentration:
    """Plasma concentration (mmol/L) = endogenous baseline + drug-derived component."""
    match administration:
        case IVBolus():
            rise = model.iv_bolus(t, administration)
        case IVInfusion():
            rise = model.iv_infusion(t, administration)
        case OralDose():
            rise = model.oral(t, administration)
        case _:
            raise TypeError(f"unsupported administration: {type(administration).__name__}")
    return baseline_mmol_l + rise