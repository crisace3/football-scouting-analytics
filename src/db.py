"""Data access layer: Supabase PostgreSQL when configured, SQLite for local/dev fallback.

Configure Streamlit secrets:
[supabase]
url = "https://YOUR-PROJECT.supabase.co"
key = "YOUR-SERVER-SIDE-KEY"
"""
import csv
import io
import json
import os
import sqlite3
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


def init_db():
    if is_supabase_configured():
        # Supabase schema is provisioned once with supabase/schema.sql.
        return
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            team TEXT DEFAULT '', position TEXT DEFAULT 'Otro', age INTEGER,
            foot TEXT DEFAULT '', competition TEXT DEFAULT '', notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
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


def add_player(name, team="", position="Otro", age=None, foot="", competition="", notes=""):
    values = dict(name=name, team=team, position=position, age=age, foot=foot,
                  competition=competition, notes=notes)
    if is_supabase_configured():
        _supabase_client().table("players").insert(values).execute()
        return
    with get_connection() as conn:
        conn.execute("INSERT INTO players(name,team,position,age,foot,competition,notes) VALUES(?,?,?,?,?,?,?)",
                     (name, team, position, age, foot, competition, notes))


def update_player(player_id, name, team, position, age, notes):
    values = dict(name=name, team=team, position=position, age=age, notes=notes)
    if is_supabase_configured():
        _supabase_client().table("players").update(values).eq("id", player_id).execute()
        return
    with get_connection() as conn:
        conn.execute("UPDATE players SET name=?,team=?,position=?,age=?,notes=? WHERE id=?",
                     (name, team, position, age, notes, player_id))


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


def import_players_csv(file_obj):
    content = file_obj.read()
    if isinstance(content, bytes):
        content = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames or "name" not in reader.fieldnames:
        raise ValueError("El CSV debe incluir al menos la columna 'name'.")
    count = 0
    for row in reader:
        name = (row.get("name") or "").strip()
        if not name:
            continue
        age_raw = (row.get("age") or "").strip()
        age = int(age_raw) if age_raw else None
        add_player(name, row.get("team", ""), row.get("position", "Otro"), age,
                   row.get("foot", ""), row.get("competition", ""), row.get("notes", ""))
        count += 1
    return count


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
        writer.writerow({key: row.get(key, "") for key in fields})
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
