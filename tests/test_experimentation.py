import pytest
from experimentation.ab_test import (approximate_sample_size, simulate, two_proportion_test,
                                    wilson_interval, sample_ratio_check, simulated_power)

def test_wilson_interval_contains_observed_rate():
    low,high=wilson_interval(50,100); assert low < .5 < high

def test_two_proportion_test_reports_lift():
    result=two_proportion_test(10,100,15,100); assert result["absolute_lift"]==pytest.approx(.05); assert 0<=result["p_value_two_sided"]<=1

def test_sample_size_increases_for_smaller_effect():
    assert approximate_sample_size(.1,.105)>approximate_sample_size(.1,.12)

def test_simulation_is_reproducible():
    assert simulate(.1,.12,1000,7)==simulate(.1,.12,1000,7)


def test_boundaries_and_equal_rates():
    assert wilson_interval(0, 10)[0] == pytest.approx(0)
    assert wilson_interval(10, 10)[1] == pytest.approx(1)
    assert two_proportion_test(0, 10, 0, 10)["p_value_two_sided"] == 1
    assert two_proportion_test(10, 10, 10, 10)["absolute_lift"] == 0
    assert two_proportion_test(0, 10, 2, 10)["relative_lift"] is None
    with pytest.raises(ValueError):
        wilson_interval(1, 0)
    with pytest.raises(ValueError):
        approximate_sample_size(.1, .1)


def test_assignment_and_power():
    assert not sample_ratio_check(500, 500)["mismatch"]
    assert sample_ratio_check(800, 200)["mismatch"]
    with pytest.raises(ValueError):
        sample_ratio_check(0, 0)
    null = simulated_power(.1, .1, 1000, 1000, repetitions=3000, seed=3)
    power = simulated_power(.1, .15, 1000, 1000, repetitions=3000, seed=3)
    assert .025 < null < .075
    assert power > .85
    assert approximate_sample_size(.1, .12, ratio=2) < approximate_sample_size(.1, .12, ratio=.5)
