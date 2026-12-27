import pytest

from mg_pk_model.domain.kidney import REFERENCE_EGFR_ML_MIN, clearance_factor, kdigo_stage


def test_reference_egfr_changes_nothing_exactly():
    assert clearance_factor(REFERENCE_EGFR_ML_MIN) == 1.0


def test_lower_egfr_lowers_clearance_but_never_to_zero():
    factors = [clearance_factor(e) for e in (90, 60, 30, 15, 5)]
    assert factors == sorted(factors, reverse=True)
    assert all(f > 0 for f in factors)


def test_renal_share_controls_how_much_follows_egfr():
    assert clearance_factor(50.0, renal_share=1.0) == pytest.approx(0.5)
    assert clearance_factor(50.0, renal_share=0.0) == pytest.approx(1.0)


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError):
        clearance_factor(0.0)
    with pytest.raises(ValueError):
        clearance_factor(50.0, renal_share=1.5)


@pytest.mark.parametrize(
    "egfr, stage",
    [(120, "G1"), (90, "G1"), (75, "G2"), (50, "G3a"), (35, "G3b"), (20, "G4"), (8, "G5")],
)
def test_kdigo_stage_boundaries(egfr, stage):
    assert kdigo_stage(egfr).startswith(stage)
