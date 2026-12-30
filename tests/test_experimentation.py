import pytest
from experimentation.ab_test import approximate_sample_size, simulate, two_proportion_test, wilson_interval

def test_wilson_interval_contains_observed_rate():
    low,high=wilson_interval(50,100); assert low < .5 < high

def test_two_proportion_test_reports_lift():
    result=two_proportion_test(10,100,15,100); assert result["absolute_lift"]==pytest.approx(.05); assert 0<=result["p_value_two_sided"]<=1

def test_sample_size_increases_for_smaller_effect():
    assert approximate_sample_size(.1,.105)>approximate_sample_size(.1,.12)

def test_simulation_is_reproducible():
    assert simulate(.1,.12,1000,7)==simulate(.1,.12,1000,7)
