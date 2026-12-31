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
