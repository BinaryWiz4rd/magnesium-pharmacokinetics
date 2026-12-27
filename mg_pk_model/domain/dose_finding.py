"""Inverse problem: which dose keeps plasma magnesium inside the target window?

The models are linear in dose, so ``concentration = baseline + dose * u(t)``
where ``u(t)`` is the response to one unit of dose.  Staying inside
``[low, high]`` over a span of time therefore reduces to two inequalities,

    baseline + dose * min(u) >= low        ->  dose >= (low  - baseline) / min(u)
    baseline + dose * max(u) <= high       ->  dose <= (high - baseline) / max(u)

which give the exact feasible dose range without any iteration.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Iterable

import numpy as np
from numpy.typing import NDArray

from .reference_data import TherapeuticWindow

_EPS = 1e-12


@dataclass(frozen=True)
class DoseRange:
    """Feasible dose as multiples of the reference dose used to compute ``u``."""

    minimum: float          # smallest dose that keeps the lower bound
    maximum: float          # largest dose that keeps the upper bound (inf if unconstrained)
    centered: float         # dose that leaves equal margin to both bounds (>= 0)
    reason: str | None      # why it is infeasible, if it is

    @property
    def feasible(self) -> bool:
        return self.reason is None


def dose_range_for_window(
    unit_rise: NDArray[np.float64], baseline_mmol_l: float, window: TherapeuticWindow
) -> DoseRange:
    """Exact dose range keeping ``baseline + dose * unit_rise`` inside ``window`` at every point."""
    u = np.asarray(unit_rise, dtype=float)
    if u.size == 0:
        raise ValueError("unit_rise must not be empty")
    u_min, u_max = float(u.min()), float(u.max())
    need_low = window.low - baseline_mmol_l        # rise needed to reach the lower bound
    room_high = window.high - baseline_mmol_l      # rise allowed before the upper bound

    if room_high < 0.0:
        return DoseRange(0.0, 0.0, 0.0, "The baseline is already above the upper bound of the window.")

    minimum = 0.0 if need_low <= 0.0 else (need_low / u_min if u_min > _EPS else math.inf)
    maximum = math.inf if u_max <= _EPS else room_high / u_max

    # "Centered": equal margin to both bounds.  When the curve starts from baseline
    # (u_min = 0) the lower margin cannot grow, so aim the peak at the middle of the
    # rise that the window allows instead.
    if u_max <= _EPS:
        centered = 0.0
    elif u_min <= _EPS:
        centered = room_high / (2.0 * u_max)
    else:
        centered = (window.high + window.low - 2.0 * baseline_mmol_l) / (u_min + u_max)
    centered = max(centered, 0.0)

    reason = None
    if math.isinf(minimum):
        reason = "The curve has not risen above baseline at the start of the span, so no dose can reach the lower bound there."
    elif minimum > maximum:
        reason = "The concentration swings more than the window is wide over this span, so no single dose fits."
    if reason is None:
        centered = min(max(centered, minimum), maximum if not math.isinf(maximum) else centered)
    return DoseRange(minimum, maximum, centered, reason)


def earliest_feasible_start(
    span_rise_for: Callable[[float], NDArray[np.float64]],
    starts: Iterable[float],
    baseline_mmol_l: float,
    window: TherapeuticWindow,
) -> float | None:
    """First start time (in ``starts``, ascending) from which the span can be held inside the window.

    ``span_rise_for(start)`` returns the unit-dose rise over the span that begins at ``start``.
    """
    for start in starts:
        if dose_range_for_window(span_rise_for(float(start)), baseline_mmol_l, window).feasible:
            return float(start)
    return None
