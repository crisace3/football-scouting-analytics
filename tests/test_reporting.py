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

 
def test_role_matrix_only_scores_directly_supported_public_metrics():
    from src.reporting import _role_metric_rows, _build_role_criterion_scores
    from src.role_profiles import get_role_profile

    players = [{"id": 1, "position": "DC"}, {"id": 2, "position": "DC"}, {"id": 3, "position": "DC"}]
    stats = {
        1: [{"sample_scope": "league", "minutes": 900, "appearances": 10, "goals": 10, "assists": 2, "competition": "League", "provider": "Official League", "source_url": "https://example.com/1"}],
        2: [{"sample_scope": "league", "minutes": 900, "appearances": 10, "goals": 5, "assists": 1, "competition": "League", "provider": "Official League", "source_url": "https://example.com/2"}],
        3: [{"sample_scope": "league", "minutes": 90, "appearances": 1, "goals": 1, "assists": 0, "competition": "League", "provider": "Official League", "source_url": "https://example.com/3"}],
    }
    items, percentiles, cohorts = _role_metric_rows(players, stats)
    profile = get_role_profile("DC", "Delantero móvil")
    scores = _build_role_criterion_scores(players[0], profile, items[1], percentiles, cohorts)
    assert scores["Finalización"]["score"] is not None
    assert scores["Finalización"]["metric"] == "goals_per90"
    assert scores["Desmarques de ruptura"]["score"] is not None
    assert scores["Desmarques de ruptura"]["assessment_type"] == "reasoned_estimate"
    assert 3 not in items


def test_goalkeeper_matrix_uses_save_percentage_only_for_shot_stopping():
    from src.reporting import _role_metric_rows, _build_role_criterion_scores
    from src.role_profiles import get_role_profile

    players = [{"id": 1, "position": "POR"}, {"id": 2, "position": "POR"}]
    stats = {
        1: [{"sample_scope": "league", "minutes": 900, "appearances": 10, "saves": 30, "metric_set": {"save_percentage": 75.0, "shots_on_target_faced": 40}, "competition": "League", "provider": "League", "source_url": "https://example.com/1"}],
        2: [{"sample_scope": "league", "minutes": 900, "appearances": 10, "saves": 20, "metric_set": {"save_percentage": 60.0, "shots_on_target_faced": 40}, "competition": "League", "provider": "League", "source_url": "https://example.com/2"}],
    }
    items, percentiles, cohorts = _role_metric_rows(players, stats)
    profile = get_role_profile("POR", "Portero de área")
    scores = _build_role_criterion_scores(players[0], profile, items[1], percentiles, cohorts)
    assert scores["Paradas y blocajes"]["score"] is not None
    assert scores["Dominio del área"]["score"] is not None
    assert scores["Dominio del área"]["assessment_type"] == "reasoned_estimate"


def test_player_with_other_position_does_not_break_the_dossiers(tmp_path, monkeypatch):
    from src import db
    from src.reporting import generate_missing_desk_reports

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Jugador Sin Demarcación", "", "Otro", 20)

    assert generate_missing_desk_reports()["created"] == 1
    assert db.list_player_scouting_reports()[0]["role"] == "Rol general"
