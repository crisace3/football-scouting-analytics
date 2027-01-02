"""Recomendaciones del planificador: a qué equipo encaja cada jugador y qué perfiles faltan."""
from src.club import data

LETTERS = "ABC"
# Atributos que más pesan en cada puesto (del portero no tenemos atributos específicos).
KEY = {
    "PORTERO": ["salto", "fuerza"],
    "LATERAL": ["velocidad", "resistencia", "centro"],
    "CENTRAL": ["fuerza", "salto", "remate_cabeza"],
    "MEDIOCENTRO": ["resistencia", "regate", "golpeo_parado"],
    "MEDIAPUNTA": ["regate", "centro", "remate"],
    "EXTREMO": ["regate", "velocidad", "centro"],
    "DELANTERO": ["remate", "velocidad", "remate_cabeza"],
}
PLURAL = {"PORTERO": "porteros", "LATERAL": "laterales", "CENTRAL": "centrales", "MEDIOCENTRO": "mediocentros",
          "MEDIAPUNTA": "mediapuntas", "EXTREMO": "extremos", "DELANTERO": "delanteros"}


def scores(players):
    """Nota de cada jugador: atributos de su puesto (70 %), minutos (30 %) y un extra por goles y asistencias."""
    season = max(players["minutos"].max(), 1)
    result = {}
    for p in players.itertuples():
        attributes = sum(getattr(p, key) for key in KEY[p.posicion]) / len(KEY[p.posicion])
        bonus = min(0.15 * (p.goles + p.asistencias), 1.5)
        result[p.id] = 0.7 * attributes + 0.3 * (10 * p.minutos / season) + bonus
    return result


def _exceptional(player, season_games, note, top_of_team, level_above):
    """Temporada fuera de lo común: más de un gol o asistencia por jornada, o muy por encima del equipo A."""
    production = player.goles + player.asistencias
    return production >= season_games or (top_of_team and note >= level_above + 1.5)


def suggestions(players, youth, category, teams, games=None):
    """{id: {"team", "kind", "why"}}: propuesta para la temporada siguiente. Nunca obliga a nada.

    Se compara a cada jugador con sus compañeros de este año:
    - "repite": rinde para seguir en su escalón.
    - "sube": lo normal para él es el escalón de arriba.
    - "llega": cambia de categoría por el camino habitual (A -> B, B -> C).
    - "excepcional": salto mayor, solo con una temporada fuera de lo común.
    - "duda": no tiene asegurado repetir; se propone un escalón más abajo.
    - "sin_datos": alevines, sin estadísticas todavía.
    """
    note = scores(players)
    games = games or max(int(players["minutos"].max() // 90), 1)
    share = players.assign(nota=players["id"].map(note))
    rank = share.groupby("equipo")["nota"].rank(pct=True)
    top = share.groupby("equipo")["nota"].transform("max") == share["nota"]
    result = {}
    for position, p in enumerate(players.itertuples()):
        name = category(p.nacimiento)
        letters = sorted(t.split()[1] for t in teams if t.split()[0] == name)
        if not letters:
            continue
        current, letter = p.equipo.split()
        index, lowest = LETTERS.index(letter), len(letters) - 1
        staying = current == name
        usual = min(index if staying else index + 1, lowest)
        level_above = share[share["equipo"] == f"{current} A"]["nota"].mean()
        figures = f"{p.minutos}' · {p.goles} G · {p.asistencias} A"
        percent = rank.iloc[position]
        if usual > 0 and _exceptional(p, games, note[p.id], top.iloc[position], level_above):
            level, kind = max(usual - 2, 0), "excepcional"
            why = (f"temporada sobresaliente: {figures}" if p.goles + p.asistencias >= games
                   else f"muy por encima del nivel de su equipo: {figures}")
        elif percent <= 0.25:
            level, kind = min(usual + 1, lowest), "duda"
            why = f"rendimiento bajo en el {p.equipo}: {figures}"
        elif staying and index > 0 and percent >= 0.75:
            level, kind, why = usual - 1, "sube", f"de los mejores del {p.equipo}: {figures}"
        else:
            level, kind, why = usual, "repite" if staying else "llega", figures
        result[p.id] = {"team": f"{name} {letters[level]}", "kind": kind, "why": why}
    for p in youth.itertuples():
        name = category(p.nacimiento)
        letters = sorted(t.split()[1] for t in teams if t.split()[0] == name)
        if letters:
            result[p.id] = {"team": f"{name} {letters[-1]}", "kind": "sin_datos", "why": "alevín, sin datos todavía"}
    return result


def required(positions_in_formation):
    """Cuántos titulares pide la formación en cada posición."""
    result = {}
    for position in positions_in_formation:
        result[position] = result.get(position, 0) + 1
    return result


def needs(roster, reference, targets, formation_positions):
    """Carencias del equipo: puestos sin gente suficiente o sin la cualidad clave.

    roster: jugadores previstos (con atributos). reference: jugadores de su categoría.
    targets: ojeados que pueden jugar en el equipo.
    """
    wanted = required(formation_positions)
    positions = roster["posicion"]
    if "MEDIAPUNTA" not in wanted:  # sin mediapunta en el sistema, juega de mediocentro
        positions = positions.replace("MEDIAPUNTA", "MEDIOCENTRO")
    result = []
    for position, starters in wanted.items():
        group = roster[positions == position]
        label = PLURAL[position]
        if len(group) < 2 * starters:
            kind = "falta" if len(group) < starters else "justo"
            text = (f"Faltan {label}" if kind == "falta" else f"Sin relevo suficiente de {label}")
            detail = f"{len(group)} para {starters} puesto{'s' if starters > 1 else ''}"
            result.append({"kind": kind, "position": position, "text": text, "detail": detail,
                           "action": f"Buscar {label} en la categoría",
                           "targets": list(targets[targets["posicion"] == position]["nombre"])})
        if position == "PORTERO" or group.empty or reference.empty:
            continue
        # la peor cualidad clave del puesto, frente a lo normal en la categoría
        best = group.sort_values(KEY[position][0], ascending=False).head(starters)
        usual = reference[reference["posicion"] == position]
        gaps = {key: best[key].mean() - usual[key].mean() for key in KEY[position]}
        worst = min(gaps, key=gaps.get)
        value = best[worst].mean()
        if gaps[worst] <= -0.8 or value < 5:
            options = targets[(targets["posicion"] == position) & (targets[worst] >= 7)]
            result.append({"kind": "nivel", "position": position,
                           "text": f"A nuestros {label} les falta {data.ATTRIBUTES[worst].lower()}",
                           "detail": f"media {value:.1f}",
                           "action": f"Perfil necesario: {position.lower()} con {data.ATTRIBUTES[worst].lower()}",
                           "targets": list(options["nombre"])})
    order = {"falta": 0, "nivel": 1, "justo": 2}
    return sorted(result, key=lambda need: order[need["kind"]])
