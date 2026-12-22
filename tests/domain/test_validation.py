import pytest

from mg_pk_model.domain.administration import IVBolus, IVInfusion, OralDose
from mg_pk_model.domain.parameters import OneCompartmentParams, TwoCompartmentParams
from mg_pk_model.domain.reference_data import TherapeuticWindow
from mg_pk_model.domain.renal import RenalCondition


@pytest.mark.parametrize("build", [
    lambda: IVBolus(0.0),
    lambda: IVInfusion(1.0, 0.0),
    lambda: OralDose(1.0, 1.5, 0.9),
    lambda: OralDose(1.0, 0.3, 0.0),
    lambda: OneCompartmentParams.from_half_life(35.0, 0.0),
    lambda: OneCompartmentParams(-1.0, 0.1),
    lambda: TwoCompartmentParams(10.0, 10.0, 0.0, 1.0),
    lambda: TherapeuticWindow(1.0, 0.5),
    lambda: RenalCondition("x", 0.5, 0.0),
])
def test_invalid_values_are_rejected_at_construction(build):
    with pytest.raises(ValueError):
        build()