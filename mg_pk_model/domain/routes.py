"""vocabulary of the domain: which structural model, and which route of administration"""

from __future__ import annotations

from enum import Enum


class ModelType(str, Enum):
    ONE_COMPARTMENT = "1C"
    TWO_COMPARTMENT = "2C"


class RouteKind(str, Enum):
    IV_BOLUS = "iv_bolus"
    IV_INFUSION = "iv_infusion"
    ORAL_CITRATE = "oral_citrate"
    ORAL_OXIDE = "oral_oxide"

    @property
    def is_oral(self) -> bool:
        return self in (RouteKind.ORAL_CITRATE, RouteKind.ORAL_OXIDE)