"""Virtual-patient generation for Monte Carlo population simulation.

Randomness is injected (a ``numpy.random.Generator``), so sampling is pure,
reproducible and testable.  The order of random draws is part of the public
behaviour: it keeps results for a given seed identical to earlier releases.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterator

import numpy as np
from numpy.typing import NDArray

from .parameters import OneCompartmentParams, TwoCompartmentParams
from .reference_data import (
    TOTAL_VOLUME_L_PER_KG,
    TWO_COMPARTMENT_REFERENCE,
    OralFormulation,
    TwoCompartmentReference,
)

Array = NDArray[np.float64]


@dataclass(frozen=True)
class VariabilitySpec:
    """inter-individual variability as coefficients of variation (unitless)."""

    body_weight: float = 0.15
    half_life: float = 0.35
    total_volume: float = 0.20
    bioavailability: float = 0.25
    absorption_rate: float = 0.30
    central_volume: float = 0.20
    peripheral_volume: float = 0.20
    intercompartmental_clearance: float = 0.30


@dataclass(frozen=True)
class PopulationSpec:
    """typical values (population means) and their variability."""

    mean_weight_kg: float
    mean_half_life_h: float
    total_volume_l_per_kg: float = TOTAL_VOLUME_L_PER_KG
    two_compartment: TwoCompartmentReference = TWO_COMPARTMENT_REFERENCE
    variability: VariabilitySpec = VariabilitySpec()
    weight_bounds_kg: tuple[float, float] = (40.0, 120.0)
    bioavailability_bounds: tuple[float, float] = (0.01, 0.99)


@dataclass(frozen=True)
class VirtualPatient:
    weight_kg: float
    half_life_h: float
    total_volume_l_per_kg: float
    central_volume_l_per_kg: float | None = None
    peripheral_volume_l_per_kg: float | None = None
    intercompartmental_clearance_l_per_h_per_kg: float | None = None
    bioavailability: float | None = None
    absorption_rate_per_h: float | None = None

    def one_compartment_params(self) -> OneCompartmentParams:
        return OneCompartmentParams.from_half_life(
            volume_l=self.total_volume_l_per_kg * self.weight_kg,
            half_life_h=self.half_life_h,
        )

    def two_compartment_params(self) -> TwoCompartmentParams:
        return TwoCompartmentParams.from_terminal_rate(
            central_volume_l=self.central_volume_l_per_kg * self.weight_kg,
            peripheral_volume_l=self.peripheral_volume_l_per_kg * self.weight_kg,
            intercompartmental_clearance_l_per_h=self.intercompartmental_clearance_l_per_h_per_kg * self.weight_kg,
            elimination_rate_per_h=math.log(2.0) / self.half_life_h,
        )


@dataclass(frozen=True)
class VirtualPopulation:
    weight_kg: Array
    half_life_h: Array
    total_volume_l_per_kg: Array
    central_volume_l_per_kg: Array | None = None
    peripheral_volume_l_per_kg: Array | None = None
    intercompartmental_clearance_l_per_h_per_kg: Array | None = None
    bioavailability: Array | None = None
    absorption_rate_per_h: Array | None = None

    def __len__(self) -> int:
        return len(self.weight_kg)

    def __iter__(self) -> Iterator[VirtualPatient]:
        def at(arr: Array | None, i: int) -> float | None:
            return None if arr is None else float(arr[i])

        for i in range(len(self)):
            yield VirtualPatient(
                weight_kg=float(self.weight_kg[i]),
                half_life_h=float(self.half_life_h[i]),
                total_volume_l_per_kg=float(self.total_volume_l_per_kg[i]),
                central_volume_l_per_kg=at(self.central_volume_l_per_kg, i),
                peripheral_volume_l_per_kg=at(self.peripheral_volume_l_per_kg, i),
                intercompartmental_clearance_l_per_h_per_kg=at(self.intercompartmental_clearance_l_per_h_per_kg, i),
                bioavailability=at(self.bioavailability, i),
                absorption_rate_per_h=at(self.absorption_rate_per_h, i),
            )


# --- distributions -------------------------------------------------------------
def lognormal(rng: np.random.Generator, mean: float, cv: float, size: int) -> Array:
    """Log-normal samples with arithmetic ``mean`` and coefficient of variation ``cv``."""
    if cv == 0.0:
        return np.full(size, mean)
    sigma2 = math.log(1.0 + cv ** 2)
    mu = math.log(mean) - 0.5 * sigma2
    return np.exp(rng.normal(mu, math.sqrt(sigma2), size))


def clipped_normal(
    rng: np.random.Generator, mean: float, cv: float, size: int, lo: float, hi: float
) -> Array:
    return np.clip(rng.normal(mean, mean * cv, size), lo, hi)


def sample_population(
    spec: PopulationSpec,
    n: int,
    rng: np.random.Generator,
    *,
    two_compartment: bool,
    formulation: OralFormulation | None = None,
) -> VirtualPopulation:
    """Draw ``n`` virtual patients.

    Draw order (do not reorder - it defines the stream for a given seed):
    weight, half-life, total volume, [Vc, Vp, Q], [F, ka].
    Total volume is always drawn, even though 2-compartment simulations do not
    use it, so that shared parameters stay identical across model types.
    """
    cv = spec.variability
    lo_w, hi_w = spec.weight_bounds_kg

    weight = clipped_normal(rng, spec.mean_weight_kg, cv.body_weight, n, lo_w, hi_w)
    half_life = lognormal(rng, spec.mean_half_life_h, cv.half_life, n)
    total_volume = lognormal(rng, spec.total_volume_l_per_kg, cv.total_volume, n)

    extras: dict[str, Array] = {}
    if two_compartment:
        ref = spec.two_compartment
        extras["central_volume_l_per_kg"] = lognormal(rng, ref.central_volume_l_per_kg, cv.central_volume, n)
        extras["peripheral_volume_l_per_kg"] = lognormal(rng, ref.peripheral_volume_l_per_kg, cv.peripheral_volume, n)
        extras["intercompartmental_clearance_l_per_h_per_kg"] = lognormal(
            rng, ref.intercompartmental_clearance_l_per_h_per_kg, cv.intercompartmental_clearance, n
        )
    if formulation is not None:
        lo_f, hi_f = spec.bioavailability_bounds
        extras["bioavailability"] = np.clip(
            lognormal(rng, formulation.bioavailability, cv.bioavailability, n), lo_f, hi_f
        )
        extras["absorption_rate_per_h"] = lognormal(
            rng, formulation.absorption_rate_per_h, cv.absorption_rate, n
        )

    return VirtualPopulation(
        weight_kg=weight, half_life_h=half_life, total_volume_l_per_kg=total_volume, **extras
    )