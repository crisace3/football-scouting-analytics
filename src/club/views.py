"""Pantallas de la app de clubes."""
from html import escape

import streamlit as st

from src.club import data

DAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre"]


def _day(date):
    return f"{DAYS[date.weekday()]} {date.day} {MONTHS[date.month - 1]}"


def _color(value):
    if value <= 2:
        return "#8f1d1d"
    if value <= 4:
        return "#d9686b"
    if value <= 6:
        return "#c99a0c"
    return "#4c9a5b" if value <= 9 else "#1f6b34"


def header(club):
    initials = "".join(word[0] for word in club["name"].split())[:3].upper()
    st.markdown(
        '<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:center">'
        '<div style="width:64px;height:64px;border-radius:12px;background:#e6f0eb;color:#0f6b47;'
        f'display:flex;align-items:center;justify-content:center;font-weight:700">{escape(initials)}</div>'
        f'<div style="flex:1 1 240px"><div style="font-size:26px;font-weight:700">{escape(club["name"])}</div>'
        f'<div style="font-size:13px;color:#4a5361">Temporada {club["season"]} · datos ficticios</div></div>'
        f'<div style="text-align:right"><b>{escape(club["coordinator"])}</b><br>'
        '<span style="font-size:12px;color:#4a5361">Coordinador del club</span></div></div>',
        unsafe_allow_html=True,
    )


def _open_team(team):
    st.session_state["nav_club"] = "Equipos"
    st.session_state["club_team"] = team


def home(players, matches, upcoming):
    st.subheader("Próximos partidos destacados")
    featured = upcoming[upcoming["equipo"].isin(data.FEATURED)]
    if featured.empty:
        st.info("No hay partidos programados.")
    for column, (_, m) in zip(st.columns(max(len(featured), 1)), featured.iterrows()):
        with column.container(border=True):
            st.caption(m["equipo"])
            st.markdown(f"**{m['rival']}**")
            st.write(f"{_day(m['fecha'])} · {m['hora']}")
            st.caption(f"{m['condicion']} · {m['lugar']}")
    st.subheader("Equipos del club")
    columns = st.columns(3)
    for index, team in enumerate(data.teams(players)):
        with columns[index % 3].container(border=True):
            squad = players[players["equipo"] == team]
            st.markdown(f"**{team}**")
            st.caption(f"{len(squad)} jugadores · {int(squad['goles'].sum())} goles")
            st.button("Ver equipo", key=f"team_{index}", on_click=_open_team, args=(team,), width="stretch")


def _report(player):
    with st.container(border=True):
        st.subheader(player["nombre"])
        st.caption(f"{player['equipo']} · {player['posicion']} · {player['pierna']} · dorsal {player['dorsal']}")
        for column, (key, label) in zip(st.columns(len(data.STATS)), data.STATS.items()):
            column.metric(label, int(player[key]))
        columns = st.columns(3)
        for index, (key, label) in enumerate(data.ATTRIBUTES.items()):
            value = int(player[key])
            columns[index % 3].markdown(
                f'<div style="font-size:13px;display:flex;justify-content:space-between"><span>{label}</span>'
                f'<b>{value}</b></div><div style="height:8px;background:#e9ecf0;border-radius:4px;margin-bottom:12px">'
                f'<div style="height:8px;border-radius:4px;width:{value * 10}%;background:{_color(value)}"></div></div>',
                unsafe_allow_html=True,
            )


def _list_with_reports(players, key):
    if players.empty:
        st.info("Ningún jugador coincide con los filtros.")
        return
    st.caption(f"{len(players)} jugadores")
    names = players.set_index("id")["nombre"]
    chosen = st.selectbox("Ver informe de", list(names.index), index=None, format_func=names.get,
                          placeholder="Elige un jugador", key=key)
    if chosen:
        _report(players[players["id"] == chosen].iloc[0])
    columns = {"dorsal": "Nº", "nombre": "Jugador", "equipo": "Equipo", "posicion": "Posición", **data.STATS}
    st.dataframe(players[list(columns)].rename(columns=columns), hide_index=True, width="stretch")


def squads(players, matches, upcoming):
    team = st.selectbox("Equipo", data.teams(players), key="club_team")
    _list_with_reports(players[players["equipo"] == team], f"report_team_{team}")


def reports(players, matches, upcoming):
    first, second, third = st.columns(3)
    name = first.text_input("Nombre del jugador", key="filter_name")
    team = second.selectbox("Equipo", data.teams(players), index=None, placeholder="Todos", key="filter_team")
    position = third.selectbox("Posición", sorted(players["posicion"].unique()), index=None,
                               placeholder="Todas", key="filter_position")
    _list_with_reports(data.filter_players(players, name, team, position), "report_filtered")


def manager_panel(clubs, codes, open_club):
    """Vista del gestor: todos los clubes y acceso a cada uno."""
    squads_by_club = {club_id: data.load(club_id)[0] for club_id in clubs}
    first, second, third = st.columns(3)
    first.metric("Clubes", len(clubs))
    second.metric("Equipos", sum(len(data.teams(p)) for p in squads_by_club.values()))
    third.metric("Jugadores", sum(len(p) for p in squads_by_club.values()))
    st.subheader("Clubes con la app")
    for club_id, club in clubs.items():
        players = squads_by_club[club_id]
        with st.container(border=True):
            info, action = st.columns([4, 1], vertical_alignment="center")
            info.markdown(f"**{club['name']}** · {club['coordinator']}")
            access = "clave configurada" if codes.get(club_id) else "sin clave todavía"
            info.caption(f"{len(data.teams(players))} equipos · {len(players)} jugadores · Acceso: {access}")
            action.button("Ver como este club", key=f"open_{club_id}", on_click=open_club,
                          args=(club_id,), width="stretch")


def pending(players, matches, upcoming):
    st.info("Esta pantalla es uno de los siguientes pasos.")


PAGES = {
    "Inicio": home,
    "Equipos": squads,
    "Informes": reports,
    "Scout": pending,
    "Análisis de vídeo": pending,
    "Próximos partidos": pending,
    "Temporada 27-28": pending,
}
