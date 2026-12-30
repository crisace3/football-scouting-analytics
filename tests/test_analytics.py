from src import analytics


def _record(pid, position="DC", minutes=900, goals90=0.5, **extra):
    return {"id": pid, "name": f"J{pid}", "position": position, "age": 20, "minutes": minutes, "goals90": goals90,
            "assists90": goals90 / 2, "ga90": goals90 * 1.5, "min_per_app": 70, **extra}


def test_missing_data_stays_missing():
    out = analytics.production("DC", None)
    assert out["goals90"] is None and out["minutes"] is None and out["save_pct"] is None


def test_percentiles_ignore_small_samples_and_other_positions():
    records = [_record(1, goals90=0.2), _record(2, goals90=0.4), _record(3, goals90=0.6),
               _record(4, minutes=90, goals90=9), _record(5, position="DFC", goals90=9)]
    assert analytics.percentiles(records, records[2])["goals90"] == (0.6, 83, 3)
    assert analytics.percentiles(records, records[3])["goals90"][1] is None


def test_similar_players_same_position_closest_first():
    records = [_record(1, goals90=0.5), _record(2, goals90=0.49), _record(3, goals90=0.05), _record(4, position="DFC")]
    found = analytics.similar_players(records, records[0])
    assert [other["id"] for _, other in found] == [2, 3]


def test_matrix_score_is_weighted_and_optional():
    assert analytics.matrix_score({"a": {"score": 8, "weight": 25}, "b": {"score": 6, "weight": 75}}) == 6.5
    assert analytics.matrix_score({}) is None
