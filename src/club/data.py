"""Carga los datos de un club desde CSV y calcula sus estadísticas."""
import json
from pathlib import Path

import pandas as pd

# Solo datos ficticios: el repositorio es público. Los clubes reales irán a la base de datos.
CLUBS_FOLDER = Path(__file__).resolve().parents[2] / "data" / "clubs"
FEATURED = ("Juvenil A", "Cadete A", "Infantil A")
ATTRIBUTES = {
    "velocidad": "Velocidad", "resistencia": "Resistencia", "fuerza": "Fuerza", "salto": "Salto",
    "remate": "Remate", "regate": "Regate", "golpeo_parado": "Golpeo parado",
    "remate_cabeza": "Remate de cabeza", "centro": "Centro",
}
STATS = {"minutos": "Minutos", "goles": "Goles", "asistencias": "Asistencias",
         "amarillas": "Amarillas", "rojas": "Rojas"}


def clubs():
    """Clubes dados de alta: {identificador: ficha}."""
    return {path.parent.name: json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(CLUBS_FOLDER.glob("*/club.json"))}


def load(club_id):
    """Devuelve (jugadores con totales, partidos, próximos partidos) de un club."""
    folder = CLUBS_FOLDER / club_id
    players = pd.read_csv(folder / "jugadores.csv")
    matches = pd.read_csv(folder / "partidos.csv")
    upcoming = pd.read_csv(folder / "proximos.csv", parse_dates=["fecha"])
    totals = matches.groupby(["id", "equipo"], as_index=False)[list(STATS)].sum()
    players = players.merge(totals, on=["id", "equipo"], how="left")
    players[list(STATS)] = players[list(STATS)].fillna(0).astype(int)
    return players, matches, upcoming


def load_targets(club_id):
    """Jugadores que el club sigue para firmar."""
    path = CLUBS_FOLDER / club_id / "objetivos.csv"
    columns = ["nombre", "nacimiento", "categoria", "posicion", "pierna", "procedencia", *ATTRIBUTES]
    return pd.read_csv(path) if path.exists() else pd.DataFrame(columns=columns)


def similar_players(target, players):
    """Jugadores del mismo puesto ordenados por parecido (100 = mismos atributos)."""
    same = players[players["posicion"] == target["posicion"]]
    keys = list(ATTRIBUTES)
    distance = (same[keys] - target[keys].astype(float)).abs().mean(axis=1)
    return same.assign(parecido=(100 - distance * 100 / 9).round().astype(int)).sort_values("parecido", ascending=False)


def load_youth(club_id):
    """Alevines del club que pueden subir la temporada siguiente."""
    path = CLUBS_FOLDER / club_id / "alevines.csv"
    columns = ["id", "nombre", "nacimiento", "equipo", "posicion"]
    return pd.read_csv(path) if path.exists() else pd.DataFrame(columns=columns)


def teams(players):
    return list(dict.fromkeys(players["equipo"]))


def record(matches, team):
    """Goles a favor por jornada de un equipo."""
    return matches[matches["equipo"] == team].groupby("jornada")["goles"].sum()


def filter_players(players, name="", team=None, position=None):
    result = players
    if name.strip():
        result = result[result["nombre"].str.contains(name.strip(), case=False, regex=False)]
    if team:
        result = result[result["equipo"] == team]
    if position:
        result = result[result["posicion"] == position]
    return result
