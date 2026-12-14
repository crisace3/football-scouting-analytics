import pytest
from src.scoring import calculate_overall

def test_calculate_overall():
    assert calculate_overall({"technical": 8, "tactical": 7, "physical": 6, "mental": 9, "decision_making": 10}) == 8.0

def test_empty_scores():
    assert calculate_overall({}) == 0.0

def test_reject_out_of_range_score():
    with pytest.raises(ValueError):
        calculate_overall({"technical": 11})
