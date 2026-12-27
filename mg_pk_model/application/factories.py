"""Factories wiring application inputs to domain models"""

from __future__ import annotations

from ..domain.models import OneCompartmentModel, TwoCompartmentModel
from ..domain.parameters import OneCompartmentParams, TwoCompartmentParams
from ..domain.reference_data import TOTAL_VOLUME_L_PER_KG
from .scenario import Scenario


def build_one_compartment(scenario: Scenario) -> OneCompartmentModel:
    p = scenario.patient
    return OneCompartmentModel(
        OneCompartmentParams.from_half_life(
            volume_l=TOTAL_VOLUME_L_PER_KG * p.weight_kg, half_life_h=p.effective_half_life_h
        )
    )


def build_two_compartment(scenario: Scenario) -> TwoCompartmentModel:
    """2C model sharing the 1C systemic clearance, ``CL = k_el * Vd`` (its in the lab report)"""
    w, d = scenario.patient.weight_kg, scenario.distribution
    one = build_one_compartment(scenario).params
    return TwoCompartmentModel(
        TwoCompartmentParams(
            central_volume_l=d.central_volume_l_per_kg * w,
            peripheral_volume_l=d.peripheral_volume_l_per_kg * w,
            intercompartmental_clearance_l_per_h=d.intercompartmental_clearance_l_per_h_per_kg * w,
            clearance_l_per_h=one.clearance_l_per_h,
        )
    )