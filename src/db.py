import csv
import io
import sqlite3
from pathlib import Path
from src.scoring import CATEGORY_FIELDS, calculate_overall

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "scouting.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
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
        """)

def _dicts(rows):
    return [dict(row) for row in rows]

def list_players():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT p.*,
            COALESCE((SELECT ROUND(AVG(e.overall), 2) FROM evaluations e WHERE e.player_id=p.id), 0) AS overall
            FROM players p ORDER BY p.name COLLATE NOCASE
        """).fetchall()
        return _dicts(rows)

def add_player(name, team="", position="Otro", age=None, foot="", competition="", notes=""):
    with get_connection() as conn:
        conn.execute("INSERT INTO players(name,team,position,age,foot,competition,notes) VALUES(?,?,?,?,?,?,?)",
                     (name, team, position, age, foot, competition, notes))

def update_player(player_id, name, team, position, age, notes):
    with get_connection() as conn:
        conn.execute("UPDATE players SET name=?,team=?,position=?,age=?,notes=? WHERE id=?",
                     (name, team, position, age, notes, player_id))

def delete_player(player_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM players WHERE id=?", (player_id,))

def add_evaluation(player_id, scores, evaluator="", context="", comments=""):
    overall = calculate_overall(scores)
    values = [float(scores[f]) for f in CATEGORY_FIELDS]
    with get_connection() as conn:
        conn.execute("""INSERT INTO evaluations(player_id,technical,tactical,physical,mental,decision_making,overall,evaluator,context,comments)
                        VALUES(?,?,?,?,?,?,?,?,?,?)""",
                     (player_id, *values, overall, evaluator, context, comments))

def get_evaluations(player_id):
    with get_connection() as conn:
        return _dicts(conn.execute("SELECT * FROM evaluations WHERE player_id=? ORDER BY created_at DESC, id DESC",
                                   (player_id,)).fetchall())

def add_match(match_date, opponent, competition="", own_team="", result="", phase="", notes=""):
    with get_connection() as conn:
        conn.execute("""INSERT INTO matches(match_date,opponent,competition,own_team,result,phase,notes)
                        VALUES(?,?,?,?,?,?,?)""",
                     (match_date, opponent, competition, own_team, result, phase, notes))

def list_matches():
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
