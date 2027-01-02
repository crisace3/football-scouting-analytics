"""Planificador de la temporada siguiente: 11 puestos y hasta 3 jugadores por puesto."""
from functools import partial

import pandas as pd
import streamlit as st

from src.club import data, style

SEASON = "27-28"
START = 2027  # año en que empieza la temporada que se planifica
# categoría -> (edad mínima, edad máxima) según el año de nacimiento
AGES = {"Alevín": (10, 11), "Infantil": (12, 13), "Cadete": (14, 15), "Juvenil": (16, 18)}
BELOW = {"Juvenil": "Cadete", "Cadete": "Infantil", "Infantil": "Alevín"}
# Filas del campo, del ataque a la portería.
FORMATIONS = {
    "4-3-3": [["EI", "DC", "ED"], ["MC", "MC", "MC"], ["LI", "DFC", "DFC", "LD"], ["POR"]],
    "4-4-2": [["DC", "DC"], ["EI", "MC", "MC", "ED"], ["LI", "DFC", "DFC", "LD"], ["POR"]],
    "4-2-3-1": [["DC"], ["EI", "MP", "ED"], ["MC", "MC"], ["LI", "DFC", "DFC", "LD"], ["POR"]],
}
ROLES = {
    "POR": ("Portero", "PORTERO"), "LD": ("Lateral derecho", "LATERAL"), "LI": ("Lateral izquierdo", "LATERAL"),
    "DFC": ("Central", "CENTRAL"), "MC": ("Mediocentro", "MEDIOCENTRO"), "MP": ("Mediapunta", "MEDIAPUNTA"),
    "ED": ("Extremo derecho", "EXTREMO"), "EI": ("Extremo izquierdo", "EXTREMO"), "DC": ("Delantero", "DELANTERO"),
}
DEPTH = 3
COLUMNS = ["equipo", "formacion", "puesto", "opcion", "id", "nombre"]


def category(born):
    """Categoría en la que estará en la temporada planificada (None: termina el ciclo)."""
    age = START - pd.Timestamp(born).year
    return next((name for name, (low, high) in AGES.items() if low <= age <= high), None)


def year_in_category(born):
    name = category(born)
    return START - pd.Timestamp(born).year - AGES[name][0] + 1 if name else None


def everyone(players, youth, targets):
    """Plantilla actual, alevines que suben y jugadores a firmar, indexados por id."""
    signings = targets.assign(id="F-" + targets["nombre"], equipo="A firmar")
    columns = ["id", "nombre", "nacimiento", "equipo", "posicion"]
    frames = [f[columns] for f in (players, youth, signings) if not f.empty]
    result = pd.concat(frames, ignore_index=True)
    result["categoria"] = result["nacimiento"].map(category)
    return result.set_index("id", drop=False)


def eligible(pool, team, include_below=True):
    """Su categoría y, si se quiere, los que suben: de la inferior, solo los de último año.

    Así, para un juvenil entran los juveniles que siguen y todos los cadetes de hoy.
    """
    target = team.split()[0]
    own = pool["categoria"] == target
    if not include_below:
        return pool[own]
    older_below = (pool["categoria"] == BELOW[target]) & (pool["nacimiento"].map(year_in_category) == 2)
    return pool[own | older_below]


def slots(formation):
    """Puestos de una formación: [(clave, puesto)], con claves estables entre formaciones."""
    seen, result = {}, []
    for row in FORMATIONS[formation]:
        for role in row:
            seen[role] = seen.get(role, 0) + 1
            result.append((f"{role}{seen[role]}", role))
    return result


def placed(plan, team):
    """Ids colocados en un equipo, contando solo los puestos de su formación."""
    entry = plan.get(team, {})
    visible = {key for key, _ in slots(entry.get("formation", "4-3-3"))}
    return [player for (key, _), player in entry.get("picks", {}).items() if key in visible and player]


def to_frame(plan, pool):
    rows = []
    for team, entry in plan.items():
        formation = entry.get("formation", "4-3-3")
        for (key, depth), player in entry.get("picks", {}).items():
            if player:
                rows.append([team, formation, key, depth + 1, player, pool.loc[player, "nombre"]])
    return pd.DataFrame(rows, columns=COLUMNS)


def from_frame(frame, pool, teams):
    """Reconstruye una planificación guardada; descarta lo que no cuadre."""
    plan = {}
    for row in frame.itertuples():
        keys = dict(slots(row.formacion)) if row.formacion in FORMATIONS else {}
        if row.equipo not in teams or row.puesto not in keys or row.opcion not in range(1, DEPTH + 1):
            continue
        if row.id not in pool.index or row.id not in eligible(pool, row.equipo).index:
            continue
        entry = plan.setdefault(row.equipo, {"formation": row.formacion, "picks": {}})
        if row.id not in entry["picks"].values():
            entry["picks"][(row.puesto, row.opcion - 1)] = row.id
    return plan


def _store(team, slot, widget):
    st.session_state["plan"][team]["picks"][slot] = st.session_state[widget]


def _store_formation(team):
    st.session_state["plan"][team]["formation"] = st.session_state[f"formation_{team}"]


def _restore(pool, teams):
    file = st.session_state.get("plan_file")
    if file is None:
        return
    try:
        st.session_state["plan"] = from_frame(pd.read_csv(file), pool, teams)
        st.session_state["plan_message"] = ("success", "Planificación recuperada.")
    except Exception:
        st.session_state["plan_message"] = ("error", "Ese archivo no es una planificación guardada desde esta app.")


def _short(team):
    parts = team.split()
    return f"{parts[0][:3]} {parts[1]}" if len(parts) == 2 else team


def _label(pool, elsewhere, role, team, player_id):
    player = pool.loc[player_id]
    text = f"{player['nombre']} · {_short(player['equipo'])}"
    if player["categoria"] != team.split()[0]:
        text = "⬆ " + text
    if player["posicion"] != ROLES[role][1]:
        text += f" · {player['posicion'].capitalize()}"
    if player_id in elsewhere:
        text += f" (ya en {elsewhere[player_id]})"
    return text


def planner(players, youth, targets):
    pool = everyone(players, youth, targets)
    teams = data.teams(players)
    plan = st.session_state.setdefault("plan", {})

    title, team_box, formation_box, toggle = st.columns([3, 1.3, 1, 1.7], vertical_alignment="bottom")
    title.markdown(f'<div class="title">Planificador {SEASON}</div><div class="sub">Elige hasta {DEPTH} jugadores '
                   'por puesto · ⬆ sube de categoría</div>', unsafe_allow_html=True)
    team = team_box.selectbox(f"Equipo {SEASON}", teams, key="plan_team")
    entry = plan.setdefault(team, {"formation": "4-3-3", "picks": {}})
    st.session_state[f"formation_{team}"] = entry["formation"]
    formation = formation_box.selectbox("Sistema", list(FORMATIONS), key=f"formation_{team}",
                                        on_change=_store_formation, args=(team,))
    include_below = toggle.toggle("Incluir categoría inferior", value=True, key="plan_below")

    available = eligible(pool, team, include_below)
    mine = placed(plan, team)
    elsewhere = {player: other for other in plan if other != team for player in placed(plan, other)}
    average = players.set_index("id")[list(data.ATTRIBUTES)].mean(axis=1)
    covered = [sum(bool(entry["picks"].get((key, d))) for d in range(DEPTH)) for key, _ in slots(formation)]
    style.html(style.tiles([
        ("Disponibles por edad", len(available)), ("Colocados", len(mine)),
        ("Puestos sin nadie", covered.count(0)), ("Puestos con solo uno", covered.count(1)),
    ], line=True))
    repeated = [pool.loc[p, "nombre"] for p in mine if p in elsewhere]
    if repeated:
        st.warning("Están también en otro equipo: " + ", ".join(repeated))

    keys = iter(slots(formation))
    with st.container(key="pitch"):
        for row in FORMATIONS[formation]:
            side = (4 - len(row)) / 2
            widths = [side, *[1] * len(row), side] if side else [1] * len(row)
            columns = st.columns(widths, gap="small")
            for column, role in zip(columns[1:] if side else columns, row):
                key, _ = next(keys)
                with column.container(key=f"slot_{team}_{key}"):
                    style.html(f'<div class="slot-name">{ROLES[role][0]}</div>')
                    for depth in range(DEPTH):
                        _pick(pool, available, elsewhere, average, team, entry, key, role, depth)

    leaving = pool[pool["categoria"].isna() & pool["equipo"].str.startswith(team.split()[0])]
    left, right = st.columns(2)
    with left.expander(f"Disponibles sin colocar ({len(available) - len(set(mine) & set(available.index))})"):
        free = available[~available["id"].isin(mine)]
        free = free.assign(posicion=free["posicion"].str.capitalize(),
                           año=free["nacimiento"].map(year_in_category).map("{}º".format))
        st.dataframe(free[["nombre", "equipo", "posicion", "categoria", "año"]].rename(columns={
            "nombre": "Jugador", "equipo": "Equipo hoy", "posicion": "Posición",
            "categoria": f"Categoría {SEASON}", "año": "Año"}), hide_index=True, width="stretch")
    with right.expander(f"Terminan ciclo y no están disponibles ({len(leaving)})"):
        st.write(", ".join(f"{p.nombre} ({_short(p.equipo)})" for p in leaving.itertuples()) or "Nadie.")

    with st.expander("Guardar y recuperar la planificación"):
        st.caption("De momento no se guarda sola: descárgala antes de cerrar sesión y súbela para seguir.")
        st.download_button("Descargar planificación", to_frame(plan, pool).to_csv(index=False).encode("utf-8-sig"),
                           f"planificacion-{SEASON}.csv", "text/csv", icon=":material/download:")
        st.file_uploader("Recuperar una planificación", type="csv", key="plan_file",
                         on_change=partial(_restore, pool, teams))
        if message := st.session_state.pop("plan_message", None):
            getattr(st, message[0])(message[1])


def _pick(pool, available, elsewhere, average, team, entry, key, role, depth):
    current = entry["picks"].get((key, depth))
    taken = set(placed({team: entry}, team)) - {current}
    # primero los de ese puesto, y dentro de cada grupo los de más nivel
    options = [p for p in available.index if p not in taken]
    options.sort(key=lambda p: (pool.loc[p, "posicion"] != ROLES[role][1], -average.get(p, 0), pool.loc[p, "nombre"]))
    if current and current not in options:
        options.insert(0, current)
    widget = f"pick_{team}_{key}_{depth}"
    st.session_state[widget] = current
    st.selectbox(f"{ROLES[role][0]} {depth + 1}", options, key=widget, placeholder=f"{depth + 1}ª opción",
                 format_func=partial(_label, pool, elsewhere, role, team), label_visibility="collapsed",
                 on_change=_store, args=(team, (key, depth), widget))
