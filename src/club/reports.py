"""Reglas de un parte de partido y cómo se suma a las estadísticas una vez aprobado."""
import pandas as pd

from src.club import data

EXTRA = ["remates_puerta", "remates", "faltas", "paradas"]  # el formulario no los pide


def validate(starters, subs, goals_for):
    """Errores de un parte (lista vacía: se puede enviar)."""
    errors = []
    chosen = [row["id"] for row in starters + subs if row["id"]]
    if sum(bool(row["id"]) for row in starters) != 11:
        errors.append("Faltan titulares: tienen que ser 11.")
    if len(chosen) != len(set(chosen)):
        errors.append("Hay un jugador puesto dos veces.")
    if any(not row["id"] and any(row[k] for k in data.STATS) for row in subs):
        errors.append("Hay datos en una casilla de suplente sin jugador.")
    played = [row for row in starters + subs if row["id"]]
    if sum(row["goles"] for row in played) > goals_for:
        errors.append("Los jugadores suman más goles que el resultado del equipo.")
    if any((row["goles"] or row["asistencias"]) and not row["minutos"] for row in played):
        errors.append("Alguien tiene goles o asistencias con 0 minutos.")
    return errors


def lineup(starters, subs):
    result = []
    for call, rows in (("TITULAR", starters), ("SUPLENTE", subs)):
        result += [{**{k: row[k] for k in ["id", *data.STATS]}, "convocatoria": call} for row in rows if row["id"]]
    return result


def merge(players, matches, approved):
    """Devuelve (jugadores, partidos) contando los partes aprobados.

    Un parte de una jornada ya cargada la sustituye; el resto de la plantilla
    queda como no convocado.
    """
    if not approved:
        return players, matches
    for report in approved:
        team, jornada = report["team"], report["jornada"]
        called = {row["id"]: row for row in report["lineup"]}
        rows = []
        for player_id in players[players["equipo"] == team]["id"]:
            row = called.get(player_id, {"id": player_id, "convocatoria": "NO CONVOCADO"})
            rows.append({"jornada": jornada, "equipo": team, "rival": report["rival"],
                         "condicion": report["condicion"], "id": player_id, "convocatoria": row["convocatoria"],
                         **{k: row.get(k, 0) for k in data.STATS}, **{k: 0 for k in EXTRA}})
        matches = matches[~((matches["equipo"] == team) & (matches["jornada"] == jornada))]
        matches = pd.concat([matches, pd.DataFrame(rows)], ignore_index=True)
    totals = matches.groupby(["id", "equipo"], as_index=False)[list(data.STATS)].sum()
    players = players.drop(columns=list(data.STATS)).merge(totals, on=["id", "equipo"], how="left")
    players[list(data.STATS)] = players[list(data.STATS)].fillna(0).astype(int)
    return players, matches
