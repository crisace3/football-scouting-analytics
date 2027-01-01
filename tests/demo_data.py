"""Fictional players for interface tests. Never loaded by the app."""
from src import db

POSITIONS = ["POR", "DFC", "LD", "LI", "MCD", "MC", "MP", "ED", "EI", "DC"]
FIRST = ["Adrián", "Bruno", "Łukasz", "Marko", "Iker", "Théo", "Nils", "Caio", "Emre", "Pau"]
LAST = ["Vidal", "Kowalski", "Šarić", "Lemaire", "Ferreira", "Aydın"]
LEAGUES = ["LaLiga Hypermotion", "Serie B", "Eredivisie", "Liga Portugal"]


def seed(per_position=5):
    db.init_db()
    count = 0
    for p_index, position in enumerate(POSITIONS):
        for i in range(per_position):
            name = f"{FIRST[(p_index + i) % len(FIRST)]} {LAST[(p_index * 2 + i) % len(LAST)]} {position}{i}"
            db.add_player(name, f"Club Demo {count % 7}", position, 18 + (count % 8), "Derecha",
                          LEAGUES[count % len(LEAGUES)], "Jugador ficticio con desborde y llegada.")
            count += 1
    for n, player in enumerate(db.list_players()):
        minutes = 120 + (n * 137) % 1500
        keeper = player["position"] == "POR"
        db.upsert_player_season_stats(player["id"], {
            "season": "2026/27", "competition": player["competition"], "team": player["team"], "provider": "Demo",
            "source_url": "https://example.com/stats", "appearances": max(2, minutes // 80), "minutes": minutes,
            "goals": 0 if keeper else (n * 3) % 9, "assists": 0 if keeper else (n * 5) % 7,
            "metric_set": {"save_percentage": 60 + n % 20} if keeper else {},
        })
    return count


def seed_directory(total=30):
    """Fictional rows for the European directory."""
    db.init_db()
    rows = []
    for n in range(total):
        known = n % 3 != 0
        rows.append({
            "espn_id": str(n), "nombre": f"{FIRST[n % len(FIRST)]} Demo {n:02d}", "equipo": f"Club Demo {n % 5}",
            "liga": LEAGUES[n % len(LEAGUES)], "posicion": POSITIONS[n % len(POSITIONS)],
            "fecha_nacimiento": "2004-02-01" if known else None, "edad": 22 if known else None,
            "comprobacion_fecha": "2 fuentes" if known else "sin dato", "pie": "Derecha" if known else "",
            "partidos_liga": 10, "titularidades_liga": 8, "minutos_liga": 90 * (n % 10 + 1), "goles_liga": n % 7,
            "asistencias_liga": n % 4, "partidos_total": 12, "minutos_total": 1000, "goles_total": n % 7,
            "asistencias_total": n % 4, "ultimo_partido": "2026-12-20", "fuente_estadisticas": "https://example.com/p",
            "fecha_corte": "2026-12-31", "comprobacion_estadisticas": "cuadran con el marcador",
            "ficha_completa": "sí" if known else "no", "idx_gol": 1 + n % 10 if n % 2 else None,
        })
    columns = db.DIRECTORY_COLUMNS
    with db.get_connection() as conn:
        conn.executemany(f"INSERT INTO player_directory ({','.join(columns)}) VALUES ({','.join('?' * len(columns))})",
                         [[r.get(c) for c in columns] for r in rows])
    return rows
