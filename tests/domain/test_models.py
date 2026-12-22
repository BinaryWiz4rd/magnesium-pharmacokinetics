"""mathematical invariants of the compartment models"""

import numpy as np
import pytest

from mg_pk_model.domain.administration import IVBolus, IVInfusion, OralDose
from mg_pk_model.domain.models import OneCompartmentModel, TwoCompartmentModel
from mg_pk_model.domain.parameters import OneCompartmentParams, TwoCompartmentParams
from mg_pk_model.domain.simulation import simulate

T_LONG = np.linspace(0.0, 3000.0, 600_001)   # long enough for AUC to reach infinity
T = np.linspace(0.0, 48.0, 500)
DOSE = 20.0  # mmol

ONE = OneCompartmentModel(OneCompartmentParams.from_half_life(35.0, 30.0))
ONE_CL = ONE.params.clearance_l_per_h
TWO = TwoCompartmentModel(TwoCompartmentParams(14.0, 21.0, 8.4, ONE_CL))  # shares the 1C clearance

ADMINS = {
    "bolus": IVBolus(DOSE),
    "infusion": IVInfusion(DOSE, 4.0),
    "oral": OralDose(DOSE, 0.31, 0.9),
}
EXPECTED_FRACTION = {"bolus": 1.0, "infusion": 1.0, "oral": 0.31}


@pytest.mark.parametrize("model", [ONE, TWO], ids=["1C", "2C"])
@pytest.mark.parametrize("kind", ADMINS)
def test_total_exposure_equals_bioavailable_dose_over_clearance(model, kind):
    rise = simulate(model, ADMINS[kind], T_LONG, 0.0)
    auc = np.trapezoid(rise, T_LONG) if hasattr(np, "trapezoid") else np.trapz(rise, T_LONG)
    expected = EXPECTED_FRACTION[kind] * DOSE / ONE_CL
    assert auc == pytest.approx(expected, rel=2e-3)


@pytest.mark.parametrize("model", [ONE, TWO], ids=["1C", "2C"])
def test_oral_and_infusion_start_at_baseline(model):
    for kind in ("infusion", "oral"):
        assert simulate(model, ADMINS[kind], T, 0.85)[0] == pytest.approx(0.85)


@pytest.mark.parametrize("model", [ONE, TWO], ids=["1C", "2C"])
def test_infusion_is_continuous_at_end_of_infusion(model):
    eps = 1e-6
    t = np.array([4.0 - eps, 4.0 + eps])
    lo, hi = simulate(model, ADMINS["infusion"], t, 0.0)
    assert lo == pytest.approx(hi, rel=1e-5)


def test_bolus_initial_concentration_is_dose_over_central_volume():
    assert simulate(ONE, ADMINS["bolus"], T, 0.0)[0] == pytest.approx(DOSE / 35.0)
    assert simulate(TWO, ADMINS["bolus"], T, 0.0)[0] == pytest.approx(DOSE / 14.0)


def test_two_compartment_reduces_to_one_when_exchange_is_negligible():
    tiny_q = TwoCompartmentModel(TwoCompartmentParams(35.0, 1e-3, 1e-9, ONE_CL))
    np.testing.assert_allclose(
        simulate(tiny_q, ADMINS["bolus"], T, 0.0), simulate(ONE, ADMINS["bolus"], T, 0.0), rtol=1e-4
    )


def test_oral_is_finite_when_ka_equals_elimination_rate():
    k = ONE.params.elimination_rate_per_h
    c = simulate(ONE, OralDose(DOSE, 0.31, k), T, 0.0)
    assert np.all(np.isfinite(c)) and c.max() > 0


def test_oral_is_finite_when_ka_equals_hybrid_rate():
    alpha = TWO.params.hybrid_constants().alpha
    c = simulate(TWO, OralDose(DOSE, 0.31, alpha), T, 0.0)
    assert np.all(np.isfinite(c))


def test_hybrid_coefficients_sum_to_one():
    h = TWO.params.hybrid_constants()
    assert h.coef_a + h.coef_b == pytest.approx(1.0)
    assert h.alpha > h.beta > 0


def test_unsupported_administration_is_rejected():
    with pytest.raises(TypeError):
        simulate(ONE, object(), T, 0.0)  # type: ignore[arg-type]