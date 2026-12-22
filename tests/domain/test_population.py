import numpy as np

from mg_pk_model.domain.population import PopulationSpec, VariabilitySpec, sample_population
from mg_pk_model.domain.reference_data import MAGNESIUM_CITRATE

SPEC = PopulationSpec(mean_weight_kg=70.0, mean_half_life_h=30.0)


def draw(seed=1, n=2000, two_compartment=False, **kw):
    return sample_population(SPEC, n, np.random.default_rng(seed), two_compartment=two_compartment, **kw)


def test_same_seed_gives_identical_population():
    a, b = draw(), draw()
    np.testing.assert_array_equal(a.weight_kg, b.weight_kg)


def test_sample_statistics_match_spec():
    pop = draw(n=20000)
    np.testing.assert_allclose(pop.half_life_h.mean(), 30.0, rtol=0.03)
    assert abs(pop.weight_kg.mean() - 70.0) < 0.5
    assert pop.weight_kg.min() >= 40.0 and pop.weight_kg.max() <= 120.0


def test_optional_blocks_only_present_when_requested():
    assert draw().central_volume_l_per_kg is None and draw().bioavailability is None
    full = draw(two_compartment=True, formulation=MAGNESIUM_CITRATE)
    assert full.central_volume_l_per_kg is not None
    assert ((full.bioavailability >= 0.01) & (full.bioavailability <= 0.99)).all()


def test_zero_cv_gives_constant_parameter():
    spec = PopulationSpec(70.0, 30.0, variability=VariabilitySpec(half_life=0.0))
    pop = sample_population(spec, 50, np.random.default_rng(0), two_compartment=False)
    assert np.all(pop.half_life_h == 30.0)


def test_iteration_yields_patients_with_params():
    patient = next(iter(draw(two_compartment=True)))
    assert patient.one_compartment_params().volume_l > 0
    assert patient.two_compartment_params().clearance_l_per_h > 0