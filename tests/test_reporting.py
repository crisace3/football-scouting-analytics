from src.reporting import _choose_role, _metric_value


def test_role_inference_uses_player_specific_descriptors():
    player = {
        "position": "ED",
        "notes": "Extremo de banda con desborde y desequilibrio en el uno contra uno.",
    }
    assert _choose_role(player) == "Extremo desequilibrante"


def test_role_inference_has_valid_default_for_each_position():
    positions = ["POR", "DFC", "LD", "LI", "MCD", "MC", "MP", "ED", "EI", "DC"]
    for position in positions:
        role = _choose_role({"position": position, "notes": ""})
        assert isinstance(role, str) and role


def test_outfield_index_uses_per90_production_not_raw_totals():
    player = {"position": "DC"}
    rows = [{
        "sample_scope": "league",
        "minutes": 900,
        "appearances": 10,
        "goals": 5,
        "assists": 2,
        "metric_set": {},
    }]
    metric, row = _metric_value(player, rows)
    assert metric == 0.7
    assert row is rows[0]


def test_goalkeeper_index_prefers_source_save_percentage():
    player = {"position": "POR"}
    rows = [{
        "sample_scope": "league",
        "minutes": 900,
        "appearances": 10,
        "metric_set": {"save_percentage": 73.5},
    }]
    metric, _ = _metric_value(player, rows)
    assert metric == 73.5


def test_no_metric_means_no_fabricated_rating():
    player = {"position": "DFC"}
    rows = [{
        "sample_scope": "league",
        "minutes": 900,
        "appearances": 10,
        "goals": None,
        "assists": None,
        "metric_set": {},
    }]
    metric, _ = _metric_value(player, rows)
    assert metric is None



def test_low_minute_player_keeps_a_partial_metric_for_shrinkage():
    player = {"position": "ED"}
    rows = [{
        "sample_scope": "league",
        "minutes": 90,
        "appearances": 2,
        "goals": 0,
        "assists": 1,
        "metric_set": {},
    }]
    metric, _ = _metric_value(player, rows)
    assert metric == 1.0
