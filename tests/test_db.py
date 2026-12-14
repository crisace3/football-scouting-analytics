import csv
import io

from src import db
from src.scoring import CATEGORY_FIELDS


def test_sqlite_crud_and_full_csv_exports(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)

    db.init_db()
    db.add_player("Jugador Prueba", "Club", "MC", 21, "Derecha", "Liga", "Notas")
    player = db.list_players()[0]
    assert player["name"] == "Jugador Prueba"

    scores = {field: 8 for field in CATEGORY_FIELDS}
    db.add_evaluation(player["id"], scores, "Analista", "Rival", "Buen partido")
    evaluations = db.get_evaluations(player["id"])
    assert len(evaluations) == 1
    assert evaluations[0]["overall"] == 8

    db.add_match("2026-12-14", "Rival", "Liga", "Club", "2-1", "Ataque", "Notas tácticas")
    assert len(db.list_matches()) == 1

    for exported in (db.export_players_csv(), db.export_evaluations_csv(), db.export_matches_csv()):
        rows = list(csv.DictReader(io.StringIO(exported.decode("utf-8-sig"))))
        assert len(rows) == 1


def test_role_evaluation_weighted_score_and_history(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Central Test", "Club", "DFC", 20)
    player = db.list_players()[0]
    scores = {
        "Anticipación": {"score": 8, "weight": 25},
        "Duelos": {"score": 6, "weight": 75},
    }
    overall = db.add_role_evaluation(player["id"], "DFC", "Central corrector", scores, "Analista")
    assert overall == 6.5
    history = db.get_role_evaluations(player["id"])
    assert len(history) == 1
    assert history[0]["scores"]["Anticipación"]["score"] == 8
    assert history[0]["overall"] == 6.5


def test_weighted_score_rejects_invalid_values():
    import pytest
    from src.scoring import calculate_weighted_score
    with pytest.raises(ValueError):
        calculate_weighted_score({"Técnica": {"score": 11, "weight": 100}})
