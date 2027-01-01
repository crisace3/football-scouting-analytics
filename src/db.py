"""Data access layer: Supabase PostgreSQL when configured, SQLite for local/dev fallback.

Configure Streamlit secrets:
[supabase]
url = "https://YOUR-PROJECT.supabase.co"
key = "YOUR-SERVER-SIDE-KEY"
"""
import csv
import io
import json
from datetime import date, datetime, timezone
import os
import sqlite3
import unicodedata
from pathlib import Path
from functools import lru_cache

from src.scoring import CATEGORY_FIELDS, calculate_overall

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "scouting.db"


def _supabase_settings():
    url = os.getenv("SUPABASE_URL", "")
    key = os.getenv("SUPABASE_KEY", "")
    try:
        import streamlit as st
        section = st.secrets.get("supabase", {})
        url = url or section.get("url", "")
        key = key or section.get("key", "")
    except Exception:
        pass
    return url, key


def is_supabase_configured():
    url, key = _supabase_settings()
    return bool(url and key)


def get_storage_backend():
    return "Supabase PostgreSQL" if is_supabase_configured() else "SQLite local"


@lru_cache(maxsize=1)
def _supabase_client():
    url, key = _supabase_settings()
    if not (url and key):
        raise RuntimeError("Supabase no está configurado. Añade SUPABASE_URL y SUPABASE_KEY en los secretos del hosting.")
    from supabase import create_client
    return create_client(url, key)


def get_connection():
    """SQLite connection used only when Supabase credentials are absent."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


DIRECTORY_TEXT = ("nombre equipo liga pais posicion grupo fecha_nacimiento comprobacion_fecha identificacion pie "
                  "temporada ultimo_partido fuente_estadisticas fecha_corte comprobacion_estadisticas ficha_completa").split()
DIRECTORY_INTEGERS = ("edad partidos_liga titularidades_liga minutos_liga goles_liga asistencias_liga tiros_liga "
                      "tiros_puerta_liga faltas_cometidas_liga faltas_recibidas_liga amarillas_liga rojas_liga "
                      "paradas_liga goles_encajados_liga partidos_total minutos_total goles_total asistencias_total").split()
DIRECTORY_INDICES = ("idx_titularidad idx_gol idx_asistencia idx_tiro idx_punteria idx_faltas_recibidas "
                     "idx_disciplina idx_paradas idx_goles_encajados").split()
DIRECTORY_COLUMNS = ["espn_id", *DIRECTORY_TEXT, *DIRECTORY_INTEGERS, *DIRECTORY_INDICES]


def list_directory(page_size=1000):
    """Whole European directory. Supabase returns 1000 rows per request, so it is read in pages."""
    if is_supabase_configured():
        client, rows = _supabase_client(), []
        while True:
            batch = (client.table("player_directory").select("*").order("espn_id")
                     .range(len(rows), len(rows) + page_size - 1).execute().data or [])
            rows.extend(batch)
            if len(batch) < page_size:
                return rows
    with get_connection() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM player_directory ORDER BY nombre")]


def init_db():
    if is_supabase_configured():
        # Supabase schema is provisioned once with supabase/schema.sql.
        return
    columns = ", ".join(["espn_id TEXT PRIMARY KEY", *(f"{c} TEXT" for c in DIRECTORY_TEXT),
                         *(f"{c} INTEGER" for c in DIRECTORY_INTEGERS), *(f"{c} REAL" for c in DIRECTORY_INDICES)])
    with get_connection() as conn:
        conn.execute(f"CREATE TABLE IF NOT EXISTS player_directory ({columns})")
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            team TEXT DEFAULT '', position TEXT DEFAULT 'Otro', age INTEGER,
            foot TEXT DEFAULT '', competition TEXT DEFAULT '', notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE UNIQUE INDEX IF NOT EXISTS idx_players_name_lower_unique
            ON players(lower(trim(name)));
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
            technical REAL NOT NULL, tactical REAL NOT NULL, physical REAL NOT NULL,
            mental REAL NOT NULL, decision_making REAL NOT NULL, overall REAL NOT NULL,
            evaluator TEXT DEFAULT '', context TEXT DEFAULT '', comments TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT, match_date TEXT NOT NULL,
            opponent TEXT NOT NULL, competition TEXT DEFAULT '', own_team TEXT DEFAULT '',
            result TEXT DEFAULT '', phase TEXT DEFAULT '', notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS role_evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
            position TEXT NOT NULL, role TEXT NOT NULL, scores TEXT NOT NULL,
            overall REAL NOT NULL, evaluator TEXT DEFAULT '', context TEXT DEFAULT '',
            comments TEXT DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS player_audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL UNIQUE REFERENCES players(id) ON DELETE CASCADE,
            date_of_birth TEXT, age_at_cutoff INTEGER, cutoff_date TEXT NOT NULL DEFAULT '2026-12-15',
            playing_team TEXT DEFAULT '', owning_club TEXT DEFAULT '', is_loan INTEGER NOT NULL DEFAULT 0,
            loan_end_date TEXT, verified_position TEXT DEFAULT '', preferred_foot TEXT DEFAULT '',
            identity_source_url TEXT DEFAULT '', club_source_url TEXT DEFAULT '',
            position_source_url TEXT DEFAULT '', foot_source_url TEXT DEFAULT '',
            verification_status TEXT NOT NULL DEFAULT 'pending', confidence TEXT NOT NULL DEFAULT 'low',
            discrepancies TEXT NOT NULL DEFAULT '[]', notes TEXT DEFAULT '', verified_at TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS player_season_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE,
            season TEXT NOT NULL, competition TEXT NOT NULL, team TEXT DEFAULT '',
            appearances INTEGER, starts INTEGER, minutes INTEGER, goals INTEGER, assists INTEGER,
            saves INTEGER, clean_sheets INTEGER, metric_set TEXT NOT NULL DEFAULT '{}',
            provider TEXT NOT NULL, source_url TEXT NOT NULL,
            retrieved_at TEXT DEFAULT CURRENT_TIMESTAMP, sample_scope TEXT NOT NULL DEFAULT 'league',
            UNIQUE(player_id, season, competition, provider, sample_scope)
        );
        CREATE TABLE IF NOT EXISTS player_scouting_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL UNIQUE REFERENCES players(id) ON DELETE CASCADE,
            report_version TEXT NOT NULL DEFAULT 'desk-scout-v1',
            assessment_basis TEXT NOT NULL DEFAULT 'public_data_review',
            report_date TEXT NOT NULL DEFAULT CURRENT_DATE,
            role TEXT NOT NULL DEFAULT '',
            current_level_score REAL, potential_score REAL, role_fit_score REAL,
            confidence TEXT NOT NULL DEFAULT 'low',
            evidence_coverage INTEGER NOT NULL DEFAULT 0,
            recommendation TEXT NOT NULL DEFAULT 'monitor',
            strengths TEXT NOT NULL DEFAULT '[]',
            development_priorities TEXT NOT NULL DEFAULT '[]',
            technical_summary TEXT NOT NULL DEFAULT '',
            tactical_summary TEXT NOT NULL DEFAULT '',
            physical_summary TEXT NOT NULL DEFAULT '',
            decision_summary TEXT NOT NULL DEFAULT '',
            evidence_summary TEXT NOT NULL DEFAULT '',
            data_limitations TEXT NOT NULL DEFAULT '[]',
            source_urls TEXT NOT NULL DEFAULT '[]',
            stats_snapshot TEXT NOT NULL DEFAULT '{}',
            criterion_scores TEXT NOT NULL DEFAULT '{}',
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS player_pipeline (
            player_id INTEGER PRIMARY KEY REFERENCES players(id) ON DELETE CASCADE,
            stage TEXT NOT NULL DEFAULT 'identificado',
            note TEXT NOT NULL DEFAULT '',
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)


def _dicts(rows):
    return [dict(row) for row in rows]


def list_players():
    if is_supabase_configured():
        client = _supabase_client()
        players = client.table("players").select("*").order("name").execute().data or []
        evaluations = client.table("evaluations").select("player_id,overall").execute().data or []
        totals = {}
        for ev in evaluations:
            bucket = totals.setdefault(ev["player_id"], [])
            bucket.append(float(ev["overall"]))
        for player in players:
            vals = totals.get(player["id"], [])
            player["overall"] = round(sum(vals) / len(vals), 2) if vals else 0
        return players
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT p.*,
            COALESCE((SELECT ROUND(AVG(e.overall), 2) FROM evaluations e WHERE e.player_id=p.id), 0) AS overall
            FROM players p ORDER BY p.name COLLATE NOCASE
        """).fetchall()
        return _dicts(rows)


VALID_PLAYER_POSITIONS = {"POR", "DFC", "LD", "LI", "MC", "MCD", "MP", "ED", "EI", "DC", "Otro"}
VALID_PLAYER_FEET = {"Derecha", "Izquierda", "Ambas", "Desconocida", ""}


def _validate_player_profile(name, position, age, foot):
    if not str(name or "").strip():
        raise ValueError("El nombre del jugador es obligatorio.")
    if position not in VALID_PLAYER_POSITIONS:
        raise ValueError("La posición no es válida.")
    try:
        numeric_age = int(age)
    except (TypeError, ValueError):
        raise ValueError("La edad debe ser un número entero entre 18 y 25.")
    if not 18 <= numeric_age <= 25:
        raise ValueError("La edad debe estar entre 18 y 25 años.")
    foot_key = str(foot or "").strip().casefold()
    foot_aliases = {
        "derecho": "Derecha", "derecha": "Derecha", "right": "Derecha",
        "izquierdo": "Izquierda", "izquierda": "Izquierda", "left": "Izquierda",
        "ambidiestro": "Ambas", "ambidextro": "Ambas", "ambas": "Ambas", "both": "Ambas",
        "desconocido": "Desconocida", "desconocida": "Desconocida", "": "Desconocida",
    }
    normalized_foot = foot_aliases.get(foot_key)
    if normalized_foot is None:
        raise ValueError("El pie dominante debe ser Derecha, Izquierda, Ambas o Desconocida.")
    return numeric_age, normalized_foot


def _assert_unique_player_name(name, exclude_id=None):
    normalized = _normalized_player_name(name)
    if not normalized:
        raise ValueError("El nombre del jugador es obligatorio.")
    if is_supabase_configured():
        rows = _supabase_client().table("players").select("id,name").execute().data or []
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute("SELECT id,name FROM players").fetchall())
    for row in rows:
        if exclude_id is not None and int(row["id"]) == int(exclude_id):
            continue
        if _normalized_player_name(row.get("name")) == normalized:
            raise ValueError(f"Ya existe un jugador con el nombre «{name.strip()}».")


def add_player(name, team="", position="Otro", age=None, foot="", competition="", notes=""):
    name = str(name or "").strip()
    age, foot = _validate_player_profile(name, position, age, foot)
    _assert_unique_player_name(name)
    values = dict(name=name, team=team, position=position, age=age,
                  competition=competition, notes=notes)
    if is_supabase_configured():
        _supabase_client().table("players").insert(values).execute()
        return
    with get_connection() as conn:
        conn.execute("INSERT INTO players(name,team,position,age,foot,competition,notes) VALUES(?,?,?,?,?,?,?)",
                     (name, team, position, age, foot, competition, notes))


def update_player(player_id, name, team, position, age, notes, foot="", competition=""):
    """Update a player and invalidate audit claims affected by profile changes."""
    values = dict(
        name=name.strip(), team=team.strip(), position=position, age=age,
        foot=foot, competition=competition, notes=notes,
    )
    values["age"], values["foot"] = _validate_player_profile(values["name"], values["position"], values["age"], values["foot"])
    _assert_unique_player_name(values["name"], exclude_id=player_id)

    if is_supabase_configured():
        client = _supabase_client()
        current_rows = (client.table("players").select(
            "name,team,position,age,foot"
        ).eq("id", player_id).limit(1).execute().data or [])
        current = current_rows[0] if current_rows else None
        client.table("players").update(values).eq("id", player_id).execute()
    else:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT name,team,position,age,foot FROM players WHERE id=?",
                (player_id,)
            ).fetchone()
            current = dict(row) if row else None
            conn.execute(
                "UPDATE players SET name=?,team=?,position=?,age=?,foot=?,competition=?,notes=? WHERE id=?",
                (values["name"], values["team"], values["position"], values["age"],
                 values["foot"], values["competition"], values["notes"], player_id)
            )

    if not current:
        return
    changed = []
    invalidation = {}
    if current.get("name") != values["name"]:
        changed.append("identidad")
        invalidation.update({
            "date_of_birth": None, "age_at_cutoff": None,
            "identity_source_url": "",
        })
    if current.get("team") != values["team"]:
        changed.append("equipo")
        invalidation.update({
            "playing_team": "", "owning_club": "", "is_loan": False,
            "loan_end_date": None, "club_source_url": "",
        })
    if current.get("position") != values["position"]:
        changed.append("posición")
        invalidation.update({"verified_position": "", "position_source_url": ""})
    if current.get("foot") != values["foot"]:
        changed.append("pie dominante")
        invalidation.update({"preferred_foot": "", "foot_source_url": ""})

    if changed:
        audit = get_player_audit(player_id)
        if audit:
            existing = audit.get("discrepancies") or []
            if isinstance(existing, str):
                try:
                    existing = json.loads(existing)
                except json.JSONDecodeError:
                    existing = [existing]
            note = "Perfil principal modificado (" + ", ".join(changed) + "); revisar de nuevo las fuentes afectadas."
            upsert_player_audit(player_id, {
                **invalidation,
                "verification_status": "pending",
                "confidence": "low",
                "verified_at": None,
                "discrepancies": list(existing) + [note],
            })


def delete_player(player_id):
    if is_supabase_configured():
        _supabase_client().table("players").delete().eq("id", player_id).execute()
        return
    with get_connection() as conn:
        conn.execute("DELETE FROM players WHERE id=?", (player_id,))


def add_evaluation(player_id, scores, evaluator="", context="", comments=""):
    overall = calculate_overall(scores)
    values = {field: float(scores[field]) for field in CATEGORY_FIELDS}
    values.update(player_id=player_id, overall=overall, evaluator=evaluator,
                  context=context, comments=comments)
    if is_supabase_configured():
        _supabase_client().table("evaluations").insert(values).execute()
        return
    ordered = [float(scores[f]) for f in CATEGORY_FIELDS]
    with get_connection() as conn:
        conn.execute("""INSERT INTO evaluations(player_id,technical,tactical,physical,mental,decision_making,overall,evaluator,context,comments)
                        VALUES(?,?,?,?,?,?,?,?,?,?)""",
                     (player_id, *ordered, overall, evaluator, context, comments))


def get_evaluations(player_id):
    if is_supabase_configured():
        return (_supabase_client().table("evaluations").select("*")
                .eq("player_id", player_id).order("created_at", desc=True).order("id", desc=True).execute().data or [])
    with get_connection() as conn:
        return _dicts(conn.execute("SELECT * FROM evaluations WHERE player_id=? ORDER BY created_at DESC, id DESC",
                                   (player_id,)).fetchall())



def add_role_evaluation(player_id, position, role, scores, evaluator="", context="", comments=""):
    """Save a role-specific assessment with a weighted score."""
    from src.scoring import calculate_weighted_score
    overall = calculate_weighted_score(scores)
    values = dict(player_id=player_id, position=position, role=role,
                  scores=scores, overall=overall, evaluator=evaluator,
                  context=context, comments=comments)
    if is_supabase_configured():
        _supabase_client().table("role_evaluations").insert(values).execute()
        return overall
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO role_evaluations
               (player_id,position,role,scores,overall,evaluator,context,comments)
               VALUES(?,?,?,?,?,?,?,?)""",
            (player_id, position, role, json.dumps(scores, ensure_ascii=False),
             overall, evaluator, context, comments),
        )
    return overall


def get_role_evaluations(player_id):
    if is_supabase_configured():
        rows = (_supabase_client().table("role_evaluations").select("*")
                .eq("player_id", player_id).order("created_at", desc=True)
                .order("id", desc=True).execute().data or [])
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute(
                "SELECT * FROM role_evaluations WHERE player_id=? ORDER BY created_at DESC, id DESC",
                (player_id,),
            ).fetchall())
    for row in rows:
        if isinstance(row.get("scores"), str):
            row["scores"] = json.loads(row["scores"])
    return rows


def add_match(match_date, opponent, competition="", own_team="", result="", phase="", notes=""):
    values = dict(match_date=match_date, opponent=opponent, competition=competition,
                  own_team=own_team, result=result, phase=phase, notes=notes)
    if is_supabase_configured():
        _supabase_client().table("matches").insert(values).execute()
        return
    with get_connection() as conn:
        conn.execute("""INSERT INTO matches(match_date,opponent,competition,own_team,result,phase,notes)
                        VALUES(?,?,?,?,?,?,?)""",
                     (match_date, opponent, competition, own_team, result, phase, notes))


def list_matches():
    if is_supabase_configured():
        return (_supabase_client().table("matches").select("*")
                .order("match_date", desc=True).order("id", desc=True).execute().data or [])
    with get_connection() as conn:
        return _dicts(conn.execute("SELECT * FROM matches ORDER BY match_date DESC, id DESC").fetchall())


def _normalized_player_name(value):
    value = unicodedata.normalize("NFKD", str(value or "").casefold())
    return "".join(char for char in value if not unicodedata.combining(char)).strip()


def import_players_csv(file_obj):
    content = file_obj.read()
    if isinstance(content, bytes):
        content = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    required = ["name", "team", "position", "age", "foot", "competition", "notes"]
    headers = [str(column or "").strip() for column in (reader.fieldnames or [])]
    if headers != required:
        raise ValueError(
            "El CSV debe contener exactamente estas 7 columnas y en este orden: "
            + ", ".join(required)
            + ". Elimina columnas auxiliares como 'index'."
        )
    if len(set(headers)) != len(headers):
        raise ValueError("El CSV contiene nombres de columna duplicados.")

    rows = list(reader)
    if any(None in row for row in rows):
        raise ValueError("Hay filas con columnas adicionales o separadores incorrectos.")
    if not rows:
        raise ValueError("El CSV no contiene jugadores.")
    if len(rows) > 500:
        raise ValueError(f"El límite por importación es 500 jugadores; el archivo contiene {len(rows)}.")

    allowed_positions = {"POR", "DFC", "LD", "LI", "MCD", "MC", "MP", "ED", "EI", "DC"}
    seen_names = set()
    for line_number, row in enumerate(rows, start=2):
        name = (row.get("name") or "").strip()
        if not name:
            raise ValueError(f"Falta el nombre del jugador en la fila {line_number}.")
        normalized = _normalized_player_name(name)
        if normalized in seen_names:
            raise ValueError(f"Nombre duplicado dentro del CSV: {name} (fila {line_number}).")
        seen_names.add(normalized)
        try:
            age = int((row.get("age") or "").strip())
        except ValueError:
            raise ValueError(f"Edad no válida para {name} (fila {line_number}).")
        if not 18 <= age <= 25:
            raise ValueError(f"{name} tiene {age} años; el rango permitido es 18–25.")
        if (row.get("position") or "").strip() not in allowed_positions:
            raise ValueError(f"Posición no válida para {name}: {row.get('position')}.")

    existing_names = {
        _normalized_player_name(player.get("name"))
        for player in list_players()
        if player.get("name")
    }
    added = 0
    skipped_names = []
    for row in rows:
        name = (row.get("name") or "").strip()
        normalized = _normalized_player_name(name)
        if normalized in existing_names:
            skipped_names.append(name)
            continue
        age = int((row.get("age") or "").strip())
        foot = (row.get("foot") or "").strip()
        add_player(name, (row.get("team") or "").strip(), row["position"].strip(), age,
                   foot, (row.get("competition") or "").strip(), (row.get("notes") or "").strip())
        existing_names.add(normalized)
        added += 1
    return {"added": added, "skipped": len(skipped_names), "skipped_names": skipped_names}



def export_players_import_template():
    """Export a CSV compatible with the player importer (no database IDs)."""
    fields = ["name", "team", "position", "age", "foot", "competition", "notes"]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for player in list_players():
        writer.writerow({key: player.get(key, "") for key in fields})
    return output.getvalue().encode("utf-8-sig")


def export_players_csv():
    output = io.StringIO()
    fields = ["id", "name", "team", "position", "age", "foot", "competition", "notes", "overall"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for player in list_players():
        writer.writerow({key: player.get(key, "") for key in fields})
    return output.getvalue().encode("utf-8-sig")


def _export_rows_csv(rows, fields):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        values = {}
        for key in fields:
            value = row.get(key, "")
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            values[key] = value
        writer.writerow(values)
    return output.getvalue().encode("utf-8-sig")


def export_evaluations_csv():
    if is_supabase_configured():
        rows = (_supabase_client().table("evaluations").select("*")
                .order("id").execute().data or [])
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute("SELECT * FROM evaluations ORDER BY id").fetchall())
    fields = ["id", "player_id", "technical", "tactical", "physical", "mental",
              "decision_making", "overall", "evaluator", "context", "comments", "created_at"]
    return _export_rows_csv(rows, fields)


def export_matches_csv():
    if is_supabase_configured():
        rows = (_supabase_client().table("matches").select("*")
                .order("id").execute().data or [])
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute("SELECT * FROM matches ORDER BY id").fetchall())
    fields = ["id", "match_date", "opponent", "competition", "own_team",
              "result", "phase", "notes", "created_at"]
    return _export_rows_csv(rows, fields)


def export_role_evaluations_csv():
    if is_supabase_configured():
        rows = (_supabase_client().table("role_evaluations").select("*")
                .order("id").execute().data or [])
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute("SELECT * FROM role_evaluations ORDER BY id").fetchall())
    fields = ["id", "player_id", "position", "role", "scores", "overall",
              "evaluator", "context", "comments", "created_at"]
    return _export_rows_csv(rows, fields)


def export_player_audits_csv():
    rows = list_player_audits()
    fields = ["id", "player_id", "date_of_birth", "age_at_cutoff", "cutoff_date",
              "playing_team", "owning_club", "is_loan", "loan_end_date",
              "verified_position", "preferred_foot", "identity_source_url",
              "club_source_url", "position_source_url", "foot_source_url",
              "verification_status", "confidence", "discrepancies", "notes",
              "verified_at", "created_at", "updated_at"]
    return _export_rows_csv(rows, fields)


def export_player_season_stats_csv():
    rows = list_all_player_season_stats()
    fields = ["id", "player_id", "season", "competition", "team", "appearances",
              "starts", "minutes", "goals", "assists", "saves", "clean_sheets",
              "metric_set", "provider", "source_url", "retrieved_at", "sample_scope"]
    return _export_rows_csv(rows, fields)


def export_player_scouting_reports_csv():
    rows = list_player_scouting_reports()
    fields = [
        "id", "player_id", "report_version", "assessment_basis", "report_date",
        "role", "current_level_score", "potential_score", "role_fit_score",
        "confidence", "evidence_coverage", "recommendation", "strengths",
        "development_priorities", "technical_summary", "tactical_summary",
        "physical_summary", "decision_summary", "evidence_summary",
        "data_limitations", "source_urls", "stats_snapshot", "criterion_scores",
        "updated_at",
    ]
    return _export_rows_csv(rows, fields)


def import_scouting_evaluations_json(file_obj):
    """Import an audited batch using only the app's existing evaluation fields and role criteria.

    JSON shape:
      {"batch_id": "...", "evaluations": [{
        "player_name": "...", "position": "DFC",
        "technical": 7.0, "tactical": 7.0, "physical": 7.0,
        "mental": 7.0, "decision_making": 7.0,
        "role": "Central constructor",
        "role_scores": {"Pase progresivo": 7.0, ...},
        "context": "...", "evidence": "...", "confidence": "media"
      }]}
    """
    from src.role_profiles import get_role_profile

    raw = file_obj.read()
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8-sig")
    payload = json.loads(raw)
    batch_id = str(payload.get("batch_id", "")).strip()
    records = payload.get("evaluations", [])
    if not batch_id or not records:
        raise ValueError("El JSON debe incluir batch_id y una lista evaluations no vacía.")
    if len(batch_id) > 80:
        raise ValueError("batch_id demasiado largo.")

    players_by_name = {
        _normalized_player_name(player["name"]): player
        for player in list_players()
    }
    added_individual = 0
    added_role = 0
    skipped = []
    for index, record in enumerate(records, start=1):
        name = str(record.get("player_name", "")).strip()
        player = players_by_name.get(_normalized_player_name(name))
        if not player:
            skipped.append(f"{name or 'Registro ' + str(index)}: jugador no encontrado")
            continue
        position = str(record.get("position", player.get("position", ""))).strip()
        if position != player.get("position"):
            skipped.append(f"{name}: posición del archivo no coincide con la ficha")
            continue
        marker = f"[AUTO-SCOUTING:{batch_id}]"
        evidence = str(record.get("evidence", "")).strip()
        confidence = str(record.get("confidence", "no indicada")).strip()
        context = (str(record.get("context", "")).strip() + " " + marker).strip()
        comments = f"Evidencia: {evidence or 'No especificada'}. Confianza: {confidence}."
        individual_fields = ("technical", "tactical", "physical", "mental", "decision_making")
        if all(field in record and record[field] is not None for field in individual_fields):
            existing = get_evaluations(player["id"])
            if not any(marker in str(item.get("context", "")) for item in existing):
                scores = {field: float(record[field]) for field in individual_fields}
                add_evaluation(player["id"], scores, "Carga de scouting auditada", context, comments)
                added_individual += 1

        role = str(record.get("role", "")).strip()
        role_values = record.get("role_scores") or {}
        if role and role_values:
            try:
                profile = get_role_profile(position, role)
            except (KeyError, TypeError):
                skipped.append(f"{name}: rol no válido ({role})")
                continue
            criteria = profile["criteria"]
            expected = {item["criterion"]: item["weight"] for item in criteria}
            if set(role_values) != set(expected):
                skipped.append(f"{name}: indicadores incompletos o distintos para {role}")
                continue
            existing_roles = get_role_evaluations(player["id"])
            already_imported = any(
                item.get("position") == position and item.get("role") == role
                and marker in str(item.get("context", ""))
                for item in existing_roles
            )
            if not already_imported:
                weighted_scores = {
                    criterion: {"score": float(role_values[criterion]), "weight": weight}
                    for criterion, weight in expected.items()
                }
                add_role_evaluation(
                    player["id"], position, role, weighted_scores,
                    "Carga de scouting auditada", context, comments
                )
                added_role += 1

    return {
        "individual_added": added_individual,
        "role_added": added_role,
        "skipped": skipped,
        "batch_id": batch_id,
    }


def upsert_player_audit(player_id, audit):
    """Persist player identity/club/position/foot provenance and its verification state."""
    allowed = {
        "date_of_birth", "age_at_cutoff", "cutoff_date", "playing_team", "owning_club",
        "is_loan", "loan_end_date", "verified_position", "preferred_foot",
        "identity_source_url", "club_source_url", "position_source_url", "foot_source_url",
        "verification_status", "confidence", "discrepancies", "notes", "verified_at",
    }
    values = {key: value for key, value in audit.items() if key in allowed}
    status = values.get("verification_status", "pending")
    confidence = values.get("confidence", "low")
    if status not in {"pending", "partial", "verified", "conflict"}:
        raise ValueError("verification_status debe ser pending, partial, verified o conflict.")
    if confidence not in {"low", "medium", "high"}:
        raise ValueError("confidence debe ser low, medium o high.")
    age = values.get("age_at_cutoff")
    if age is not None and not 0 <= int(age) <= 60:
        raise ValueError("age_at_cutoff no es una edad válida.")
    dob = values.get("date_of_birth")
    cutoff = values.get("cutoff_date", "2026-12-15")
    if dob and age is not None:
        dob_date = date.fromisoformat(str(dob))
        cutoff_date = date.fromisoformat(str(cutoff))
        calculated_age = cutoff_date.year - dob_date.year - (
            (cutoff_date.month, cutoff_date.day) < (dob_date.month, dob_date.day)
        )
        if int(age) != calculated_age:
            raise ValueError(
                f"Edad incoherente: la fecha de nacimiento implica {calculated_age} años "
                f"a {cutoff_date.isoformat()}, no {age}."
            )
    if status == "verified":
        required_verified = (
            "date_of_birth", "playing_team", "verified_position", "preferred_foot",
            "identity_source_url", "club_source_url", "position_source_url", "foot_source_url",
        )
        missing_verified = [key for key in required_verified if not values.get(key)]
        if missing_verified:
            raise ValueError(
                "No se puede marcar como verified: faltan " + ", ".join(missing_verified)
            )
        for key in ("identity_source_url", "club_source_url", "position_source_url", "foot_source_url"):
            if not str(values[key]).startswith(("https://", "http://")):
                raise ValueError(f"{key} debe ser una URL http(s).")
    values["player_id"] = int(player_id)
    if is_supabase_configured():
        # PostgREST expects native JSON values for jsonb columns; serializing
        # first would store a JSON string instead of an array/object.
        return (_supabase_client().table("player_audit")
                .upsert(values, on_conflict="player_id").execute().data or [])
    if "discrepancies" in values and not isinstance(values["discrepancies"], str):
        values["discrepancies"] = json.dumps(values["discrepancies"], ensure_ascii=False)
    columns = list(values)
    placeholders = ",".join("?" for _ in columns)
    updates = ",".join(f"{key}=excluded.{key}" for key in columns if key != "player_id")
    action = f"DO UPDATE SET {updates}, updated_at=CURRENT_TIMESTAMP" if updates else "DO NOTHING"
    with get_connection() as conn:
        conn.execute(
            f"INSERT INTO player_audit ({','.join(columns)}) VALUES ({placeholders}) "
            f"ON CONFLICT(player_id) {action}",
            [values[key] for key in columns],
        )


def list_player_audits():
    """Fetch all audit records in one round trip for dashboard views."""
    if is_supabase_configured():
        rows = (_supabase_client().table("player_audit").select("*")
                .order("player_id").execute().data or [])
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute("SELECT * FROM player_audit ORDER BY player_id").fetchall())
    for row in rows:
        if isinstance(row.get("discrepancies"), str):
            try:
                row["discrepancies"] = json.loads(row["discrepancies"])
            except json.JSONDecodeError:
                pass
    return rows


def list_all_player_season_stats():
    """Fetch all season-stat rows in one round trip for dashboard views."""
    if is_supabase_configured():
        rows = (_supabase_client().table("player_season_stats").select("*")
                .order("player_id").order("season", desc=True).execute().data or [])
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute(
                "SELECT * FROM player_season_stats ORDER BY player_id, season DESC, id DESC"
            ).fetchall())
    for row in rows:
        if isinstance(row.get("metric_set"), str):
            try:
                row["metric_set"] = json.loads(row["metric_set"])
            except json.JSONDecodeError:
                pass
    return rows


def get_player_audit(player_id):
    if is_supabase_configured():
        rows = (_supabase_client().table("player_audit").select("*")
                .eq("player_id", player_id).limit(1).execute().data or [])
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute(
                "SELECT * FROM player_audit WHERE player_id=?", (player_id,)
            ).fetchall())
    for row in rows:
        if isinstance(row.get("discrepancies"), str):
            try:
                row["discrepancies"] = json.loads(row["discrepancies"])
            except json.JSONDecodeError:
                pass
    return rows[0] if rows else None


def upsert_player_season_stats(player_id, stats):
    """Upsert one provider/competition/season stat line without mixing scopes."""
    required = ("season", "competition", "provider", "source_url")
    missing = [key for key in required if not stats.get(key)]
    if missing:
        raise ValueError("Faltan campos obligatorios de estadísticas: " + ", ".join(missing))
    allowed = {
        "season", "competition", "team", "appearances", "starts", "minutes",
        "goals", "assists", "saves", "clean_sheets", "metric_set",
        "provider", "source_url", "retrieved_at", "sample_scope",
    }
    values = {key: value for key, value in stats.items() if key in allowed}
    scope = values.get("sample_scope", "league")
    if scope not in {"league", "all_competitions", "cup", "international", "unknown"}:
        raise ValueError("sample_scope no válido.")
    if not str(values.get("source_url", "")).startswith(("https://", "http://")):
        raise ValueError("source_url debe ser una URL http(s) verificable.")
    values["player_id"] = int(player_id)
    for field in ("appearances", "starts", "minutes", "goals", "assists", "saves", "clean_sheets"):
        value = values.get(field)
        if value is not None:
            numeric = int(value)
            if float(value) != numeric:
                raise ValueError(f"{field} debe ser un número entero.")
            if numeric < 0:
                raise ValueError(f"{field} no puede ser negativo.")
            values[field] = numeric
    if values.get("starts") is not None and values.get("appearances") is not None:
        if int(values["starts"]) > int(values["appearances"]):
            raise ValueError("Las titularidades no pueden superar las apariciones.")
    conflict = "player_id,season,competition,provider,sample_scope"
    if is_supabase_configured():
        # Keep metric_set as a dict/list so the jsonb column stores JSON, not
        # a JSON-encoded text scalar.
        return (_supabase_client().table("player_season_stats")
                .upsert(values, on_conflict=conflict).execute().data or [])
    if "metric_set" in values and not isinstance(values["metric_set"], str):
        values["metric_set"] = json.dumps(values["metric_set"], ensure_ascii=False)
    columns = list(values)
    placeholders = ",".join("?" for _ in columns)
    updates = ",".join(f"{key}=excluded.{key}" for key in columns
                       if key not in {"player_id", "season", "competition", "provider", "sample_scope"})
    action = f"DO UPDATE SET {updates}" if updates else "DO NOTHING"
    with get_connection() as conn:
        conn.execute(
            f"INSERT INTO player_season_stats ({','.join(columns)}) VALUES ({placeholders}) "
            f"ON CONFLICT(player_id,season,competition,provider,sample_scope) "
            f"{action}",
            [values[key] for key in columns],
        )


def get_player_season_stats(player_id, season=None):
    if is_supabase_configured():
        query = (_supabase_client().table("player_season_stats").select("*")
                 .eq("player_id", player_id))
        if season:
            query = query.eq("season", season)
        rows = query.order("season", desc=True).execute().data or []
    else:
        with get_connection() as conn:
            if season:
                raw = conn.execute(
                    "SELECT * FROM player_season_stats WHERE player_id=? AND season=? ORDER BY season DESC, id DESC",
                    (player_id, season),
                ).fetchall()
            else:
                raw = conn.execute(
                    "SELECT * FROM player_season_stats WHERE player_id=? ORDER BY season DESC, id DESC",
                    (player_id,),
                ).fetchall()
            rows = _dicts(raw)
    for row in rows:
        if isinstance(row.get("metric_set"), str):
            try:
                row["metric_set"] = json.loads(row["metric_set"])
            except json.JSONDecodeError:
                pass
    return rows


def import_player_audit_stats_json(file_obj):
    """Import source-linked audit records and season stat lines by player name."""
    raw = file_obj.read()
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8-sig")
    payload = json.loads(raw)
    batch_id = str(payload.get("batch_id", "")).strip()
    records = payload.get("players", [])
    if not batch_id or not isinstance(records, list) or not records:
        raise ValueError("El JSON debe incluir batch_id y una lista players no vacía.")
    if len(batch_id) > 80:
        raise ValueError("batch_id demasiado largo.")
    if len(records) > 500:
        raise ValueError("El lote supera el máximo de 500 jugadores.")
    players_by_name = {
        _normalized_player_name(player["name"]): player
        for player in list_players()
    }
    audit_count = 0
    stats_count = 0
    skipped = []
    for record in records:
        name = str(record.get("player_name", "")).strip()
        player = players_by_name.get(_normalized_player_name(name))
        if not player:
            skipped.append(f"{name or 'Sin nombre'}: jugador no encontrado")
            continue
        audit = record.get("audit") or {}
        if audit:
            upsert_player_audit(player["id"], audit)
            audit_count += 1
        for stat in record.get("stats") or []:
            try:
                upsert_player_season_stats(player["id"], stat)
                stats_count += 1
            except (ValueError, TypeError) as exc:
                skipped.append(f"{name}: estadística omitida ({exc})")
    return {"batch_id": batch_id, "audit_records": audit_count,
            "stat_lines": stats_count, "skipped": skipped}


def upsert_player_scouting_report(player_id, report):
    """Persist a source-traceable, desk-based scouting report without claiming live-match observation."""
    allowed = {
        "report_version", "assessment_basis", "report_date", "role",
        "current_level_score", "potential_score", "role_fit_score",
        "confidence", "evidence_coverage", "recommendation", "strengths",
        "development_priorities", "technical_summary", "tactical_summary",
        "physical_summary", "decision_summary", "evidence_summary",
        "data_limitations", "source_urls", "stats_snapshot", "criterion_scores",
    }
    values = {key: value for key, value in report.items() if key in allowed}
    values["player_id"] = int(player_id)
    if values.get("confidence", "low") not in {"low", "medium", "high"}:
        raise ValueError("Nivel de confianza no válido.")
    if values.get("recommendation", "monitor") not in {
        "priority_watch", "watch", "monitor", "insufficient_evidence", "not_a_fit"
    }:
        raise ValueError("Recomendación no válida.")
    coverage = int(values.get("evidence_coverage", 0))
    if not 0 <= coverage <= 100:
        raise ValueError("La cobertura de evidencia debe estar entre 0 y 100.")
    for key in ("current_level_score", "potential_score", "role_fit_score"):
        score = values.get(key)
        if score is not None and not 1 <= float(score) <= 10:
            raise ValueError(f"{key} debe estar entre 1 y 10.")
    for key in ("strengths", "development_priorities", "data_limitations", "source_urls", "stats_snapshot", "criterion_scores"):
        values.setdefault(key, [] if key in {"strengths", "development_priorities", "data_limitations", "source_urls"} else {})
    if is_supabase_configured():
        return (_supabase_client().table("player_scouting_reports")
                .upsert(values, on_conflict="player_id").execute().data or [])
    json_fields = {"strengths", "development_priorities", "data_limitations", "source_urls", "stats_snapshot", "criterion_scores"}
    for key in json_fields:
        values[key] = json.dumps(values[key], ensure_ascii=False)
    columns = list(values)
    placeholders = ",".join("?" for _ in columns)
    updates = ",".join(f"{key}=excluded.{key}" for key in columns if key != "player_id")
    with get_connection() as conn:
        conn.execute(
            f"INSERT INTO player_scouting_reports ({','.join(columns)}) VALUES ({placeholders}) "
            f"ON CONFLICT(player_id) DO UPDATE SET {updates}, updated_at=CURRENT_TIMESTAMP",
            [values[key] for key in columns],
        )


def upsert_player_scouting_reports_bulk(reports):
    """Bulk-upsert reports by player id to keep startup time bounded."""
    rows = []
    for report in reports:
        row = dict(report)
        row["player_id"] = int(row["player_id"])
        rows.append(row)
    if not rows:
        return []
    if is_supabase_configured():
        return (_supabase_client().table("player_scouting_reports")
                .upsert(rows, on_conflict="player_id").execute().data or [])
    for row in rows:
        player_id = row.pop("player_id")
        upsert_player_scouting_report(player_id, row)
    return rows


def list_player_scouting_reports():
    if is_supabase_configured():
        rows = (_supabase_client().table("player_scouting_reports").select("*")
                .order("player_id").execute().data or [])
    else:
        with get_connection() as conn:
            rows = _dicts(conn.execute(
                "SELECT * FROM player_scouting_reports ORDER BY player_id"
            ).fetchall())
    json_fields = {"strengths", "development_priorities", "data_limitations", "source_urls", "stats_snapshot", "criterion_scores"}
    for row in rows:
        for key in json_fields:
            if isinstance(row.get(key), str):
                try:
                    row[key] = json.loads(row[key])
                except json.JSONDecodeError:
                    row[key] = [] if key in {"strengths", "development_priorities", "data_limitations", "source_urls"} else {}
    return rows


# --- Recruitment pipeline -------------------------------------------------
PIPELINE_STAGES = {
    "identificado": "Identificado",
    "seguimiento": "En seguimiento",
    "video": "Visionado de vídeo",
    "informe": "Informe listo",
    "recomendado": "Recomendado",
    "descartado": "Descartado",
}


def list_pipeline():
    if is_supabase_configured():
        return _supabase_client().table("player_pipeline").select("*").order("player_id").execute().data or []
    with get_connection() as conn:
        return _dicts(conn.execute("SELECT * FROM player_pipeline ORDER BY player_id").fetchall())


def set_pipeline(player_id, stage, note=""):
    """Add a player to the pipeline or move it to another stage."""
    if stage not in PIPELINE_STAGES:
        raise ValueError("Fase de seguimiento no válida.")
    values = {"player_id": int(player_id), "stage": stage, "note": str(note or "").strip()}
    if is_supabase_configured():
        values["updated_at"] = datetime.now(timezone.utc).isoformat()
        _supabase_client().table("player_pipeline").upsert(values, on_conflict="player_id").execute()
        return
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO player_pipeline(player_id,stage,note) VALUES(?,?,?) "
            "ON CONFLICT(player_id) DO UPDATE SET stage=excluded.stage, note=excluded.note, updated_at=CURRENT_TIMESTAMP",
            (values["player_id"], stage, values["note"]),
        )


def remove_pipeline(player_id):
    if is_supabase_configured():
        _supabase_client().table("player_pipeline").delete().eq("player_id", player_id).execute()
        return
    with get_connection() as conn:
        conn.execute("DELETE FROM player_pipeline WHERE player_id=?", (player_id,))


def export_pipeline_csv():
    return _export_rows_csv(list_pipeline(), ["player_id", "stage", "note", "updated_at"])
