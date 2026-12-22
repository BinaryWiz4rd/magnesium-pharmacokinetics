"""value objects describing how magnesium enters the body"""

from __future__ import annotations

from dataclasses import dataclass

from .validation import require_positive


@dataclass(frozen=True)
class IVBolus:
    dose_mmol: float

    def __post_init__(self) -> None:
        require_positive("dose_mmol", self.dose_mmol)


@dataclass(frozen=True)
class IVInfusion:
    dose_mmol: float
    duration_h: float

    def __post_init__(self) -> None:
        require_positive("dose_mmol", self.dose_mmol)
        require_positive("duration_h", self.duration_h)


@dataclass(frozen=True)
class OralDose:
    dose_mmol: float
    bioavailability: float
    absorption_rate_per_h: float

    def __post_init__(self) -> None:
        require_positive("dose_mmol", self.dose_mmol)
        require_positive("absorption_rate_per_h", self.absorption_rate_per_h)
        if not 0 < self.bioavailability <= 1:
            raise ValueError(f"bioavailability must be in (0, 1], got {self.bioavailability!r}")


Administration = IVBolus | IVInfusion | OralDose