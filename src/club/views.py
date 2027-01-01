"""Pantallas de la app de clubes."""
from functools import partial
from html import escape

import plotly.graph_objects as go
import streamlit as st

from src.club import data, style

DAYS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre"]
# Apartados de Informes: título del menú -> posiciones que incluye (None: todas).
LINES = {
    "Todos los jugadores": None,
    "Porteros": ["PORTERO"],
    "Defensas": ["LATERAL", "CENTRAL"],
    "Centrocampistas": ["MEDIOCENTRO", "MEDIAPUNTA"],
    "Atacantes": ["EXTREMO", "DELANTERO"],
}
ROW = 28  # alto de fila: una plantilla entera cabe sin desplazarse


def _day(date):
    return f"{DAYS[date.weekday()]} {date.day} {MONTHS[date.month - 1]}"


def club_bar(club):
    style.html(
        f'<div class="club-bar"><div class="crest">{style.crest(club["name"])}</div>'
        f'<div style="flex:1 1 200px"><div class="club-name">{escape(club["name"])}</div>'
        f'<div class="sub">Temporada {club["season"]} · datos ficticios</div></div>'
        f'<div style="text-align:right"><b style="font-size:13px">{escape(club["coordinator"])}</b>'
        '<div class="sub">Coordinador del club</div></div></div>'
    )


def _slug(text):
    return text.lower().replace(" ", "-").replace("ú", "u").replace("é", "e").replace("í", "i")


def home(players, matches, upcoming, team_pages):
    featured = upcoming[upcoming["equipo"].isin(data.FEATURED)]
    style.html('<div class="section">Próximos partidos destacados</div>')
    if featured.empty:
        st.info("No hay partidos programados.")
    for column, (_, m) in zip(st.columns(max(len(featured), 1)), featured.iterrows()):
        column.markdown(
            f'<div class="match"><div class="team">{escape(m["equipo"])}</div>'
            f'<div class="rival">{escape(m["rival"])}</div>'
            f'<div class="when">{_day(m["fecha"])} · {m["hora"]}<br>{escape(m["condicion"])} · {escape(m["lugar"])}</div></div>',
            unsafe_allow_html=True,
        )
    left, right = st.columns([3, 2], gap="large")
    with left:
        style.html('<div class="section">Equipos del club</div>')
        columns = st.columns(3)
        for index, team in enumerate(data.teams(players)):
            squad = players[players["equipo"] == team]
            with columns[index % 3].container(border=True):
                if team_pages:
                    st.page_link(team_pages[team], label=f"**{team}**")
                else:
                    st.markdown(f"**{team}**")
                st.caption(f"{len(squad)} jugadores · {int(squad['goles'].sum())} goles")
    with right:
        style.html('<div class="section">Máximos goleadores</div>')
        top = players.sort_values(["goles", "asistencias"], ascending=False).head(8)
        columns = {"nombre": "Jugador", "equipo": "Equipo", "goles": "Goles", "asistencias": "Asist."}
        st.dataframe(top[list(columns)].rename(columns=columns), hide_index=True, width="stretch", row_height=ROW)


def last_matches(matches, player_id, count=6):
    mine = matches[matches["id"] == player_id].sort_values("jornada", ascending=False).head(count)
    table = mine[["jornada", "rival", "convocatoria", "minutos", "goles", "asistencias"]].rename(columns={
        "jornada": "J", "rival": "Rival", "convocatoria": "Convocatoria", "minutos": "Min",
        "goles": "Goles", "asistencias": "Asist."})
    table["Convocatoria"] = table["Convocatoria"].str.capitalize()
    table["Tarjetas"] = ["Roja" if red else "Amarilla" if yellow else ""
                         for red, yellow in zip(mine["rojas"], mine["amarillas"])]
    return table


def _attribute_bars(player):
    return '<div class="attrs">' + "".join(
        f'<div class="attr"><div class="row"><span>{label}</span><b>{int(player[key])}</b></div>'
        f'<div class="track"><i style="width:{int(player[key]) * 10}%;background:{style.color(player[key])}"></i></div></div>'
        for key, label in data.ATTRIBUTES.items()) + "</div>"


def _identity(player):
    st.markdown(f'<div class="title">{escape(player["nombre"])}</div>'
                f'<div class="sub">{escape(player["equipo"])} · {player["posicion"].capitalize()} · '
                f'{player["pierna"].capitalize()} · dorsal {player["dorsal"]}</div>', unsafe_allow_html=True)


def quick_card(player, matches):
    """Ficha junto a la plantilla: cifras, últimos partidos y atributos."""
    with st.container(border=True):
        _identity(player)
        style.html(style.tiles([(label, int(player[key])) for key, label in data.STATS.items()]))
        style.html('<div class="section">Últimos partidos</div>')
        st.dataframe(last_matches(matches, player["id"]), hide_index=True, width="stretch", row_height=ROW)
        style.html('<div class="section">Atributos</div>' + _attribute_bars(player))


def radar(player, average):
    labels = list(data.ATTRIBUTES.values())
    keys = list(data.ATTRIBUTES)
    figure = go.Figure()
    for name, values, line, fill in (
        ("Media de su posición", [average[k] for k in keys], "#9aa6b8", "rgba(154,166,184,.15)"),
        (player["nombre"], [player[k] for k in keys], style.GREEN, "rgba(15,122,82,.28)"),
    ):
        figure.add_trace(go.Scatterpolar(r=values + values[:1], theta=labels + labels[:1], name=name,
                                         fill="toself", line={"color": line, "width": 2}, fillcolor=fill))
    figure.update_layout(
        polar={"radialaxis": {"range": [0, 10], "tickfont": {"size": 9}}, "angularaxis": {"tickfont": {"size": 11}}},
        legend={"orientation": "h", "y": -0.12}, height=330, margin={"l": 60, "r": 60, "t": 20, "b": 20},
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return figure


def full_report(player, players, matches):
    """Informe: radar frente a su posición, fortalezas, a mejorar y últimos partidos."""
    average = players[players["posicion"] == player["posicion"]][list(data.ATTRIBUTES)].mean()
    ordered = sorted(data.ATTRIBUTES, key=lambda key: -player[key])
    with st.container(border=True):
        _identity(player)
        style.html(style.tiles([(label, int(player[key])) for key, label in data.STATS.items()]))
        st.plotly_chart(radar(player, average), width="stretch", config={"displayModeBar": False})
        chips = lambda keys, kind: "".join(
            f'<span class="chip {kind}">{data.ATTRIBUTES[k]} {int(player[k])}</span>' for k in keys)
        style.html('<div class="section">Puntos fuertes</div>' + chips(ordered[:3], "good")
                   + '<div class="section">A mejorar</div>' + chips(ordered[-2:], "bad"))
        style.html('<div class="section">Últimos partidos</div>')
        st.dataframe(last_matches(matches, player["id"]), hide_index=True, width="stretch", row_height=ROW)


def _player_table(players, columns, key):
    """Tabla en la que se pincha un jugador; devuelve el elegido (el primero si no hay elección)."""
    event = st.dataframe(
        players[list(columns)].rename(columns=columns), hide_index=True, width="stretch", row_height=ROW,
        height=ROW * (min(len(players), 20) + 1) + 3, on_select="rerun", selection_mode="single-row", key=key,
    )
    rows = event.selection.rows
    return players.iloc[rows[0] if rows and rows[0] < len(players) else 0]


def squad(players, matches, upcoming, team, team_pages):
    members = players[players["equipo"] == team].sort_values("dorsal")
    title, picker = st.columns([4, 1], vertical_alignment="center")
    title.markdown(f'<div class="title">{escape(team)}</div><div class="sub">{len(members)} jugadores · '
                   'pincha en un jugador para ver su ficha</div>', unsafe_allow_html=True)
    names = data.teams(players)
    chosen = picker.selectbox("Equipo", names, index=names.index(team), key=f"pick_{team}",
                              label_visibility="collapsed")
    if chosen != team and team_pages:
        st.switch_page(team_pages[chosen])
    left, right = st.columns([3, 2], gap="medium")
    with left:
        members = members.assign(posicion=members["posicion"].str.capitalize())
        columns = {"dorsal": "Nº", "nombre": "Jugador", "posicion": "Posición", "minutos": "Min",
                   "goles": "Goles", "asistencias": "Asist.", "amarillas": "TA", "rojas": "TR"}
        player = players.loc[_player_table(members, columns, f"squad_{team}").name]
    with right:
        quick_card(player, matches)


def reports(players, matches, upcoming, line):
    positions = LINES[line]
    base = players if positions is None else players[players["posicion"].isin(positions)]
    title, search, team_box, position_box = st.columns([2, 2, 1, 1], vertical_alignment="bottom")
    title.markdown(f'<div class="title">Informes</div><div class="sub">{line}</div>', unsafe_allow_html=True)
    name = search.text_input("Nombre del jugador", key=f"name_{line}", placeholder="Buscar jugador")
    team = team_box.selectbox("Equipo", data.teams(players), index=None, placeholder="Todos", key=f"team_{line}")
    position = position_box.selectbox("Posición", sorted(base["posicion"].unique()), index=None,
                                      placeholder="Todas", key=f"position_{line}")
    found = data.filter_players(base, name, team, position)
    if found.empty:
        st.info("Ningún jugador coincide con los filtros.")
        return
    found = found.sort_values(["goles", "minutos"], ascending=False)
    scorer, assistant = found.iloc[0], found.sort_values("asistencias", ascending=False).iloc[0]
    style.html(style.tiles([
        ("Jugadores", len(found)), ("Goles", int(found["goles"].sum())),
        (f"Más goles · {scorer['nombre']}", int(scorer["goles"])),
        (f"Más asistencias · {assistant['nombre']}", int(assistant["asistencias"])),
        ("Minutos por jugador", int(found["minutos"].mean())),
    ]))
    left, right = st.columns([3, 2], gap="medium")
    with left:
        found = found.assign(posicion=found["posicion"].str.capitalize())
        columns = {"nombre": "Jugador", "equipo": "Equipo", "posicion": "Posición", "minutos": "Min",
                   "goles": "Goles", "asistencias": "Asist."}
        player = players.loc[_player_table(found, columns, f"report_{line}").name]
    with right:
        full_report(player, players, matches)


def upcoming_matches(players, matches, upcoming):
    style.html('<div class="title">Próximos partidos y horarios</div>')
    table = upcoming.sort_values(["fecha", "hora"]).assign(fecha=lambda t: t["fecha"].map(_day))
    table = table[["equipo", "rival", "fecha", "hora", "condicion", "lugar"]]
    table.columns = ["Equipo", "Rival", "Día", "Hora", "Condición", "Lugar"]
    st.dataframe(table, hide_index=True, width="stretch")


def pending(title):
    style.html(f'<div class="title">{escape(title)}</div>')
    st.info("Esta pantalla es uno de los siguientes pasos.")


def navigation(players, matches, upcoming):
    """Menú superior: cada sección con su desplegable."""
    team_pages = {}
    for team in data.teams(players):
        team_pages[team] = st.Page(partial(squad, players, matches, upcoming, team, team_pages),
                                   title=team, url_path=_slug(team))
    menu = {
        "": [st.Page(partial(home, players, matches, upcoming, team_pages), title="Inicio",
                     url_path="inicio", default=True)],
        "Equipos": list(team_pages.values()),
        "Informes": [st.Page(partial(reports, players, matches, upcoming, line), title=line,
                             url_path="informes-" + _slug(line)) for line in LINES],
        "Scout": [st.Page(partial(pending, "Jugadores a firmar"), title="Jugadores a firmar", url_path="scout")],
        "Análisis de vídeo": [st.Page(partial(pending, "Análisis de vídeo"), title="Vídeos", url_path="video")],
        "Partidos": [st.Page(partial(upcoming_matches, players, matches, upcoming),
                             title="Próximos partidos y horarios", url_path="partidos")],
        "Temporada 27-28": [st.Page(partial(pending, "Planificador 27-28"), title="Planificador",
                                    url_path="temporada-27-28")],
    }
    return st.navigation(menu, position="top")


def manager_panel(clubs, codes, open_club):
    """Vista del gestor: todos los clubes y acceso a cada uno."""
    squads_by_club = {club_id: data.load(club_id)[0] for club_id in clubs}
    style.html(style.tiles([
        ("Clubes", len(clubs)),
        ("Equipos", sum(len(data.teams(p)) for p in squads_by_club.values())),
        ("Jugadores", sum(len(p) for p in squads_by_club.values())),
        ("Con clave de acceso", sum(bool(codes.get(c)) for c in clubs)),
    ]))
    style.html('<div class="section">Clubes con la app</div>')
    for club_id, club in clubs.items():
        players = squads_by_club[club_id]
        with st.container(border=True):
            mark, info, action = st.columns([1, 10, 3], vertical_alignment="center")
            mark.markdown(f'<div class="crest">{style.crest(club["name"])}</div>', unsafe_allow_html=True)
            info.markdown(f"**{club['name']}** · {club['coordinator']}")
            access = "clave configurada" if codes.get(club_id) else "sin clave todavía"
            info.caption(f"{len(data.teams(players))} equipos · {len(players)} jugadores · Acceso: {access}")
            action.button("Ver como este club", key=f"open_{club_id}", on_click=open_club,
                          args=(club_id,), width="stretch")
