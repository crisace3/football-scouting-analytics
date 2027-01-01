"""Temporary: fictional data with some pipeline entries and evaluations."""
from src import db
from src.reporting import generate_missing_desk_reports
from tests.demo_data import seed, seed_directory

seed()
seed_directory(60)
generate_missing_desk_reports()
players = db.list_players()
for n, player in enumerate(players[::4]):
    db.set_pipeline(player["id"], list(db.PIPELINE_STAGES)[n % 6], "Visto en directo, repetir visionado.")
for player in players[::6]:
    db.add_evaluation(player["id"], {"technical": 7, "tactical": 6, "physical": 7, "mental": 6, "decision_making": 8},
                      "Analista demo", "Partido ficticio", "Observación de prueba.")
db.add_match("2026-12-20", "Club Demo 3", "Serie B", "Club Demo 1", "2-1", "Ataque", "Partido ficticio de prueba.")
