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
    signings = signings.assign(fichado=signings.get("fichado", pd.Series("NO", index=signings.index)))
    columns = ["id", "nombre", "nacimiento", "equipo", "posicion"]
    players = players.assign(fichado="")
    youth = youth.assign(fichado="")
    columns.append("fichado")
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


def taken(plan):
    """{id: equipo} de todos los ya colocados: nadie puede estar dos veces."""
    return {player: team for team in plan for player in placed(plan, team)}


def assign(plan, team, slot, player):
    """Coloca (o quita, con None) a un jugador y lo borra de cualquier otro hueco."""
    for entry in plan.values():
        entry["picks"] = {key: value for key, value in entry["picks"].items() if value != player}
    picks = plan[team]["picks"]
    picks.pop(slot, None)
    if player:
        picks[slot] = player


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
    plan, used = {}, set()
    for row in frame.itertuples():
        keys = dict(slots(row.formacion)) if row.formacion in FORMATIONS else {}
        if row.equipo not in teams or row.puesto not in keys or row.opcion not in range(1, DEPTH + 1):
            continue
        if row.id in used or row.id not in pool.index or row.id not in eligible(pool, row.equipo).index:
            continue
        entry = plan.setdefault(row.equipo, {"formation": row.formacion, "picks": {}})
        entry["picks"][(row.puesto, row.opcion - 1)] = row.id
        used.add(row.id)
    return plan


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


def _compact(name):
    parts = name.split()
    return f"{parts[0][0]}. {parts[1]}" if len(parts) > 1 else name


def _status(player):
    if player["equipo"] != "A firmar":
        return ""
    return "✅ " if str(player["fichado"]).upper() == "SI" else "👀 "


def picker(pool, average, team, role, slot):
    """Elegir jugador para un hueco: del club (equipo a equipo) u ojeados."""
    plan = st.session_state["plan"]
    used = taken(plan)
    current = plan[team]["picks"].get(slot)
    available = eligible(pool, team)

    def choose(player):
        assign(plan, team, slot, player)
        st.session_state["plan_done"] = True

    if current:
        st.button(f"Quitar a {pool.loc[current, 'nombre']}", key="plan_remove", icon=":material/close:",
                  on_click=choose, args=(None,))
    source = st.segmented_control("Origen", ["Jugadores del club", "Ojeados"], default="Jugadores del club",
                                  key="plan_source", label_visibility="collapsed")
    if source == "Ojeados":
        shown = available[available["equipo"] == "A firmar"]
        st.caption("✅ fichado · 👀 ojeado, sin fichar")
    else:
        club = available[available["equipo"] != "A firmar"]
        order = list(AGES)[::-1]  # Juvenil, Cadete, Infantil, Alevín
        names = sorted(club["equipo"].unique(), key=lambda n: (order.index(n.split()[0]), n))
        if not names:
            st.info("No hay jugadores del club que puedan estar en este equipo.")
            return
        chosen = st.pills("Equipo de hoy", names, default=team if team in names else names[0],
                          key=f"plan_from_{team}") or names[0]
        shown = club[club["equipo"] == chosen]
    if shown.empty:
        st.info("No hay ninguno que pueda estar en este equipo por edad.")
        return
    position = ROLES[role][1]
    ordered = sorted(shown.index, key=lambda p: (p in used, pool.loc[p, "posicion"] != position,
                                                 -average.get(p, 0), pool.loc[p, "nombre"]))
    with st.container(height=380, border=False, key="plan_list"):
        columns = st.columns(2)
        for index, player_id in enumerate(ordered):
            player = pool.loc[player_id]
            up = "⬆ " if player["categoria"] != team.split()[0] else ""
            detail = f"{player['posicion'].capitalize()} · {year_in_category(player['nacimiento'])}º año"
            if player_id in used:
                detail = f"🔒 ya en {used[player_id]}"
            columns[index % 2].button(
                f"{_status(player)}{up}**{player['nombre']}**  \n{detail}", key=f"opt_{player_id}", width="stretch",
                disabled=player_id in used, on_click=choose, args=(player_id,))


@st.dialog("Elegir jugador", width="large")
def _dialog(pool, average, team, role, slot):
    st.markdown(f"**{ROLES[role][0]}** · opción {slot[1] + 1} · {team} {SEASON}")
    picker(pool, average, team, role, slot)
    if st.session_state.pop("plan_done", False):
        st.rerun()


def planner(players, youth, targets):
    pool = everyone(players, youth, targets)
    teams = data.teams(players)
    plan = st.session_state.setdefault("plan", {})
    average = players.set_index("id")[list(data.ATTRIBUTES)].mean(axis=1)
    st.session_state.pop("plan_done", None)

    field, side = st.columns([10, 11], gap="large")
    with side:
        style.html(f'<div class="title">Planificador {SEASON}</div><div class="sub">Pulsa un hueco del campo '
                   f'para elegir jugador. Hasta {DEPTH} por puesto · ⬆ sube de categoría</div>')
        team_box, formation_box = st.columns(2)
        team = team_box.selectbox(f"Equipo {SEASON}", teams, key="plan_team")
        entry = plan.setdefault(team, {"formation": "4-3-3", "picks": {}})
        st.session_state[f"formation_{team}"] = entry["formation"]
        formation = formation_box.selectbox("Sistema", list(FORMATIONS), key=f"formation_{team}",
                                            on_change=_store_formation, args=(team,))
        available = eligible(pool, team)
        used = taken(plan)
        free = available[~available["id"].isin(used)]
        covered = [sum(bool(entry["picks"].get((key, d))) for d in range(DEPTH)) for key, _ in slots(formation)]
        style.html(style.tiles([
            ("Libres por edad", len(free)), ("Colocados", len(placed(plan, team))),
            ("Puestos sin nadie", covered.count(0)), ("Con solo uno", covered.count(1)),
        ]))
        leaving = pool[pool["categoria"].isna() & pool["equipo"].str.startswith(team.split()[0])]
        with st.expander(f"Disponibles sin colocar ({len(free)})"):
            table = free.assign(posicion=free["posicion"].str.capitalize(),
                                año=free["nacimiento"].map(year_in_category).map("{}º".format))
            st.dataframe(table[["nombre", "equipo", "posicion", "año"]].rename(columns={
                "nombre": "Jugador", "equipo": "Equipo hoy", "posicion": "Posición", "año": "Año"}),
                hide_index=True, width="stretch")
        with st.expander(f"Terminan ciclo y no están disponibles ({len(leaving)})"):
            st.write(", ".join(f"{p.nombre} ({_short(p.equipo)})" for p in leaving.itertuples()) or "Nadie.")
        with st.expander("Guardar y recuperar la planificación"):
            st.caption("De momento no se guarda sola: descárgala antes de cerrar sesión y súbela para seguir.")
            st.download_button("Descargar planificación", to_frame(plan, pool).to_csv(index=False).encode("utf-8-sig"),
                               f"planificacion-{SEASON}.csv", "text/csv", icon=":material/download:")
            st.file_uploader("Recuperar una planificación", type="csv", key="plan_file",
                             on_change=partial(_restore, pool, teams))
            if message := st.session_state.pop("plan_message", None):
                getattr(st, message[0])(message[1])

    keys = iter(slots(formation))
    with field, st.container(key="pitch"):
        for row in FORMATIONS[formation]:
            side_space = (4 - len(row)) / 2
            widths = [side_space, *[1] * len(row), side_space] if side_space else [1] * len(row)
            columns = st.columns(widths, gap="small")
            for column, role in zip(columns[1:] if side_space else columns, row):
                key, _ = next(keys)
                with column.container(key=f"slot_{key}"):
                    style.html(f'<div class="slot-name">{ROLES[role][0]}</div>')
                    for depth in range(DEPTH):
                        _slot_button(pool, average, team, entry, key, role, depth)


def _slot_button(pool, average, team, entry, key, role, depth):
    current = entry["picks"].get((key, depth))
    label, tip = f"＋ {depth + 1}ª opción", "Elegir jugador"
    if current:
        player = pool.loc[current]
        up = "⬆ " if player["categoria"] != team.split()[0] else ""
        label = f"{_status(player)}{up}{_compact(player['nombre'])}"
        tip = f"{player['nombre']} · {player['equipo']} · {player['posicion'].capitalize()}"
    if st.button(label, key=f"{'full' if current else 'free'}_{key}_{depth}", help=tip, width="stretch"):
        _dialog(pool, average, team, role, (key, depth))
