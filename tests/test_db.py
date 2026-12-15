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
    db.add_role_evaluation(
        player["id"], "MC", "Box-to-box",
        {"progresion": {"score": 8, "weight": 100}},
        "Analista", "Liga", "Prueba de exportación"
    )
    db.upsert_player_audit(player["id"], {
        "verification_status": "partial",
        "confidence": "medium",
        "playing_team": "Club",
        "club_source_url": "https://example.com/club",
    })
    db.upsert_player_season_stats(player["id"], {
        "season": "2026/27", "competition": "Liga",
        "provider": "Proveedor", "source_url": "https://example.com/stats",
        "appearances": 5, "minutes": 300,
    })

    for exported in (db.export_players_csv(), db.export_evaluations_csv(), db.export_matches_csv(), db.export_role_evaluations_csv(), db.export_player_audits_csv(), db.export_player_season_stats_csv()):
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



def test_bulk_scouting_import_is_idempotent(tmp_path, monkeypatch):
    import json
    from src.role_profiles import get_role_profile

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Central Test", "Club", "DFC", 20)
    profile = get_role_profile("DFC", "Central constructor")
    role_scores = {item["criterion"]: 6.5 for item in profile["criteria"]}
    payload = {
        "batch_id": "test-batch-001",
        "evaluations": [{
            "player_name": "Central Test",
            "position": "DFC",
            "technical": 6, "tactical": 6, "physical": 6,
            "mental": 6, "decision_making": 6,
            "role": "Central constructor",
            "role_scores": role_scores,
            "context": "Prueba con datos de temporada",
            "evidence": "Fuente de prueba",
            "confidence": "media",
        }],
    }
    raw = json.dumps(payload).encode("utf-8")
    first = db.import_scouting_evaluations_json(io.BytesIO(raw))
    second = db.import_scouting_evaluations_json(io.BytesIO(raw))
    player = db.list_players()[0]
    assert first["individual_added"] == 1
    assert first["role_added"] == 1
    assert second["individual_added"] == 0
    assert second["role_added"] == 0
    assert len(db.get_evaluations(player["id"])) == 1
    assert len(db.get_role_evaluations(player["id"])) == 1


def test_bulk_scouting_import_rejects_mismatched_position(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Central Test", "Club", "DFC", 20)
    payload = {
        "batch_id": "test-batch-002",
        "evaluations": [{
            "player_name": "Central Test", "position": "MC",
            "technical": 6, "tactical": 6, "physical": 6,
            "mental": 6, "decision_making": 6,
        }],
    }
    result = db.import_scouting_evaluations_json(io.BytesIO(json.dumps(payload).encode()))
    assert result["individual_added"] == 0
    assert result["skipped"]


def test_csv_import_rejects_extra_index_column(tmp_path, monkeypatch):
    import pytest
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    header = "index,name,team,position,age,foot,competition,notes\n"
    rows = "".join(
        f'{i},Player {i},Club,DFC,20,Derecha,Liga,\n'
        for i in range(100)
    )
    with pytest.raises(ValueError, match="exactamente"):
        db.import_players_csv(io.BytesIO((header + rows).encode("utf-8")))


def test_audit_and_stats_upsert_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Audit Test", "Club", "MC", 21)
    player = db.list_players()[0]
    db.upsert_player_audit(player["id"], {
        "verification_status": "partial",
        "confidence": "medium",
        "preferred_foot": "Derecha",
        "discrepancies": ["Fecha de nacimiento pendiente"],
    })
    audit = db.get_player_audit(player["id"])
    assert audit["verification_status"] == "partial"
    assert audit["discrepancies"] == ["Fecha de nacimiento pendiente"]
    assert len(db.list_player_audits()) == 1

    db.upsert_player_season_stats(player["id"], {
        "season": "2026/27", "competition": "Liga",
        "provider": "Proveedor", "source_url": "https://example.com/player",
        "appearances": 10, "starts": 8, "minutes": 720,
        "metric_set": {"xg": 2.4},
    })
    stats = db.get_player_season_stats(player["id"])
    assert len(stats) == 1
    assert stats[0]["metric_set"]["xg"] == 2.4
    assert len(db.list_all_player_season_stats()) == 1


def test_verified_audit_requires_sources_and_consistent_age(tmp_path, monkeypatch):
    import pytest
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Verified Test", "Club", "MC", 21)
    player = db.list_players()[0]
    with pytest.raises(ValueError, match="No se puede marcar"):
        db.upsert_player_audit(player["id"], {
            "verification_status": "verified",
            "confidence": "high",
        })
    with pytest.raises(ValueError, match="Edad incoherente"):
        db.upsert_player_audit(player["id"], {
            "date_of_birth": "2005-12-20",
            "age_at_cutoff": 21,
            "cutoff_date": "2026-12-15",
            "verification_status": "partial",
        })


def test_player_csv_import_adds_once_with_exact_schema(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    header = "name,team,position,age,foot,competition,notes\n"
    rows = "".join(
        f'Player {i},Club,DFC,20,Derecha,Liga,\n'
        for i in range(100)
    )
    raw = (header + rows).encode("utf-8")
    first = db.import_players_csv(io.BytesIO(raw))
    second = db.import_players_csv(io.BytesIO(raw))
    assert first["added"] == 100
    assert second["added"] == 0
    assert second["skipped"] == 100
    assert len(db.list_players()) == 100


def test_all_position_role_profiles_have_weights_summing_to_100():
    from src.role_profiles import POSITIONS, get_roles, get_role_profile
    for position in POSITIONS:
        for role in get_roles(position):
            profile = get_role_profile(position, role)
            assert sum(item["weight"] for item in profile["criteria"]) == 100


def test_audit_stats_json_import_is_idempotent(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Batch Player", "Club", "DFC", 20)
    payload = {
        "batch_id": "audit-batch-01",
        "players": [{
            "player_name": "Batch Player",
            "audit": {
                "verification_status": "partial",
                "confidence": "medium",
                "playing_team": "Club",
                "club_source_url": "https://example.com/club",
            },
            "stats": [{
                "season": "2026/27",
                "competition": "League",
                "provider": "Provider",
                "source_url": "https://example.com/stats",
                "appearances": 5,
                "minutes": 300,
            }],
        }],
    }
    raw = json.dumps(payload).encode("utf-8")
    first = db.import_player_audit_stats_json(io.BytesIO(raw))
    second = db.import_player_audit_stats_json(io.BytesIO(raw))
    player = db.list_players()[0]
    assert first["audit_records"] == 1
    assert first["stat_lines"] == 1
    assert second["audit_records"] == 1
    assert second["stat_lines"] == 1
    assert len(db.list_player_audits()) == 1
    assert len(db.list_all_player_season_stats()) == 1


def test_supabase_jsonb_upserts_keep_native_json_values(monkeypatch):
    captured = {}

    class Query:
        def __init__(self, table_name):
            self.table_name = table_name

        def upsert(self, values, on_conflict=None):
            captured[self.table_name] = values
            return self

        def execute(self):
            return type("Response", (), {"data": [captured[self.table_name]]})()

    class Client:
        def table(self, table_name):
            return Query(table_name)

    monkeypatch.setattr(db, "is_supabase_configured", lambda: True)
    monkeypatch.setattr(db, "_supabase_client", lambda: Client())

    db.upsert_player_audit(7, {
        "verification_status": "partial",
        "confidence": "medium",
        "discrepancies": ["DOB pendiente", {"field": "foot", "status": "unknown"}],
    })
    assert isinstance(captured["player_audit"]["discrepancies"], list)
    assert captured["player_audit"]["discrepancies"][0] == "DOB pendiente"

    db.upsert_player_season_stats(7, {
        "season": "2026/27",
        "competition": "Liga",
        "provider": "Proveedor",
        "source_url": "https://example.com/stats",
        "metric_set": {"xg": 1.25, "notes": ["dato contextual"]},
    })
    assert isinstance(captured["player_season_stats"]["metric_set"], dict)
    assert captured["player_season_stats"]["metric_set"]["xg"] == 1.25


def test_update_player_edits_foot_and_competition(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Perfil Test", "Club", "MC", 21, "Derecha", "Liga antigua", "Notas")
    player = db.list_players()[0]
    db.update_player(player["id"], "Perfil Test", "Nuevo club", "MCD", 22,
                     "Actualizado", "Ambas", "Liga nueva")
    updated = db.list_players()[0]
    assert updated["team"] == "Nuevo club"
    assert updated["position"] == "MCD"
    assert updated["age"] == 22
    assert updated["foot"] == "Ambas"
    assert updated["competition"] == "Liga nueva"



def test_app_password_verification():
    from src.auth import verify_app_password
    assert verify_app_password("correct horse battery", "correct horse battery")
    assert not verify_app_password("wrong", "correct horse battery")
    assert not verify_app_password("", "correct horse battery")
    assert not verify_app_password("anything", "")


def test_player_csv_import_accepts_small_batches_and_exports_importable_schema(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    raw = (
        "name,team,position,age,foot,competition,notes\n"
        "Player One,Club,DFC,20,Derecha,Liga,\n"
    ).encode("utf-8")
    result = db.import_players_csv(io.BytesIO(raw))
    assert result["added"] == 1
    exported = db.export_players_import_template().decode("utf-8-sig")
    assert exported.splitlines()[0] == "name,team,position,age,foot,competition,notes"
    assert "Player One" in exported


def test_player_profile_edit_invalidates_audit_fields(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("Audit Edit Test", "Old Club", "MC", 21, "Derecha", "League", "")
    player = db.list_players()[0]
    db.upsert_player_audit(player["id"], {
        "verification_status": "verified",
        "confidence": "high",
        "date_of_birth": "2005-01-01",
        "age_at_cutoff": 21,
        "cutoff_date": "2026-12-15",
        "playing_team": "Old Club",
        "verified_position": "MC",
        "preferred_foot": "Derecha",
        "identity_source_url": "https://example.com/identity",
        "club_source_url": "https://example.com/club",
        "position_source_url": "https://example.com/position",
        "foot_source_url": "https://example.com/foot",
    })
    db.update_player(player["id"], "Audit Edit Test", "New Club", "MCD", 21,
                     "", "Izquierda", "League")
    audit = db.get_player_audit(player["id"])
    assert audit["verification_status"] == "pending"
    assert audit["confidence"] == "low"
    assert audit["playing_team"] == ""
    assert audit["verified_position"] == ""
    assert audit["preferred_foot"] == ""
    assert audit["club_source_url"] == ""
    assert audit["position_source_url"] == ""
    assert audit["foot_source_url"] == ""
    assert audit["discrepancies"]


def test_manual_player_add_and_edit_reject_normalized_duplicates(tmp_path, monkeypatch):
    import pytest
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    db.add_player("José Álvarez", "Club", "MC", 21)
    with pytest.raises(ValueError, match="Ya existe"):
        db.add_player("jose alvarez", "Otro club", "MC", 22)
    db.add_player("Pedro Ruiz", "Club", "DFC", 20)
    players = {p["name"]: p for p in db.list_players()}
    with pytest.raises(ValueError, match="Ya existe"):
        db.update_player(players["Pedro Ruiz"]["id"], "JOSE ALVAREZ", "Club",
                         "DFC", 20, "", "", "")


def test_manual_player_create_validates_scouting_range_and_fields(tmp_path, monkeypatch):
    import pytest
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    db.init_db()
    with pytest.raises(ValueError, match="18 y 25"):
        db.add_player("Too Young", "Club", "DFC", 17, "Derecha")
    with pytest.raises(ValueError, match="posición"):
        db.add_player("Bad Position", "Club", "Portero", 20, "Derecha")
    with pytest.raises(ValueError, match="pie dominante"):
        db.add_player("Bad Foot", "Club", "DFC", 20, "Right Foot")
    db.add_player("Valid Player", "Club", "DFC", 18, "Desconocida")
    assert len(db.list_players()) == 1
