"""Pantallas de la app de clubes."""
from functools import partial
from html import escape
from urllib.parse import quote_plus

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.club import data, forms, style
from src.club.planner import planner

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
            best = squad.sort_values(["goles", "asistencias"], ascending=False).iloc[0]
            with columns[index % 3].container(border=True, key=f"card_team_{index}"):
                style.html(
                    f'<div class="team-head {escape(team.split()[0].lower())}"><div class="name">{escape(team)}</div>'
                    f'<div class="nums"><span><b>{len(squad)}</b>jugadores</span>'
                    f'<span><b>{int(squad["goles"].sum())}</b>goles</span>'
                    f'<span><b>{matches[matches["equipo"] == team]["jornada"].nunique()}</b>partidos</span></div>'
                    f'<div class="best">⚽ {escape(best["nombre"])} · {int(best["goles"])}</div></div>'
                )
                if team_pages:
                    st.page_link(team_pages[team], label="Ver plantilla", icon=":material/groups:")
    with right:
        style.html('<div class="section">Máximos goleadores</div>')
        style.html(ranking(players.sort_values(["goles", "asistencias"], ascending=False).head(8)))


def ranking(top):
    most = max(int(top["goles"].max()), 1)
    return "".join(
        f'<div class="rank{" top" if place <= 3 else ""}"><div class="pos">{place}</div>'
        f'<div class="who">{escape(p["nombre"])} <small>· {escape(p["equipo"])}</small>'
        f'<div class="track"><i style="width:{100 * int(p["goles"]) // most}%;background:{style.GREEN}"></i></div></div>'
        f'<div class="num"><b>{int(p["goles"])}</b>goles</div>'
        f'<div class="num"><b>{int(p["asistencias"])}</b>asist.</div></div>'
        for place, (_, p) in enumerate(top.iterrows(), start=1))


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
    style.html(f'<div class="player-head"><div class="dorsal">{int(player["dorsal"])}</div><div>'
               f'<div class="name">{escape(player["nombre"])}</div>'
               f'<div class="sub">{escape(player["equipo"])} · {player["posicion"].capitalize()} · '
               f'{player["pierna"].capitalize()}</div></div></div>')


def _games(matches, player_id):
    rows = []
    for _, game in last_matches(matches, player_id).iterrows():
        call = game["Convocatoria"]
        kind = {"Titular": "titular", "Suplente": "suplente"}.get(call, "no")
        extra = f' · ⚽ {game["Goles"]}' if game["Goles"] else ""
        extra += f' · 👟 {game["Asist."]}' if game["Asist."] else ""
        extra += {"Amarilla": " · 🟨", "Roja": " · 🟥"}.get(game["Tarjetas"], "")
        rows.append(f'<div class="game"><span class="j">J{game["J"]}</span><span>{escape(game["Rival"])}</span>'
                    f'<span class="badge {kind}">{call}</span><span><b>{game["Min"]}\'</b>{extra}</span></div>')
    return "".join(rows)


def quick_card(player, matches):
    """Ficha junto a la plantilla: cifras, últimos partidos y atributos."""
    with st.container(border=True, key="card_player"):
        _identity(player)
        style.html(style.tiles([(label, int(player[key])) for key, label in data.STATS.items()]))
        style.html('<div class="section">Últimos partidos</div>' + _games(matches, player["id"]))
        style.html('<div class="section">Atributos</div>' + _attribute_bars(player))


def radar(player, other, other_name="Media de su posición"):
    labels = list(data.ATTRIBUTES.values())
    keys = list(data.ATTRIBUTES)
    figure = go.Figure()
    for name, values, line, fill in (
        (other_name, [other[k] for k in keys], "#9aa6b8", "rgba(154,166,184,.15)"),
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
    with st.container(border=True, key="card_report"):
        _identity(player)
        style.html(style.tiles([(label, int(player[key])) for key, label in data.STATS.items()]))
        st.plotly_chart(radar(player, average), width="stretch", config={"displayModeBar": False})
        chips = lambda keys, kind: "".join(
            f'<span class="chip {kind}">{data.ATTRIBUTES[k]} {int(player[k])}</span>' for k in keys)
        style.html('<div class="section">Puntos fuertes</div>' + chips(ordered[:3], "good")
                   + '<div class="section">A mejorar</div>' + chips(ordered[-2:], "bad"))
        style.html('<div class="section">Últimos partidos</div>' + _games(matches, player["id"]))


def _player_table(players, columns, key, config):
    """Tabla en la que se pincha un jugador; devuelve el elegido (el primero si no hay elección)."""
    event = st.dataframe(
        players[list(columns)].rename(columns=columns), hide_index=True, width="stretch", row_height=ROW,
        height=ROW * (min(len(players), 20) + 1) + 3, on_select="rerun", selection_mode="single-row", key=key, column_config=config,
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
    selected = st.session_state.get(f"sel_{team}", members.iloc[0]["id"])
    with left, st.container(key="grid_squad"):
        columns = st.columns(2)
        half = (len(members) + 1) // 2
        for index, (_, p) in enumerate(members.iterrows()):
            columns[index // half].button(
                f":green-badge[{p['dorsal']}] **{p['nombre']}**  \n"
                f"{p['posicion'].capitalize()} · {p['minutos']}' · ⚽ {p['goles']} · 👟 {p['asistencias']}",
                key=f"pl_{p['id']}", width="stretch", type="primary" if p["id"] == selected else "secondary",
                on_click=st.session_state.__setitem__, args=(f"sel_{team}", p["id"]),
            )
    with right:
        quick_card(members[members["id"] == selected].iloc[0], matches)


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
        config = {
            "Min": st.column_config.ProgressColumn("Minutos", format="%d", min_value=0, max_value=int(players["minutos"].max())),
            "Goles": st.column_config.ProgressColumn("Goles", format="%d", min_value=0, max_value=int(players["goles"].max())),
        }
        player = players.loc[_player_table(found, columns, f"report_{line}", config).name]
    with right:
        full_report(player, players, matches)


def _map_link(match):
    """Enlace del estadio que aporte el club (columna «enlace») o, si no, búsqueda en el mapa."""
    link = str(match.get("enlace", ""))
    if link.startswith("https://"):
        return escape(link), "📍 Ver estadio"
    return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(match["lugar"]), "📍 Buscar en el mapa"


def fixtures(upcoming):
    cards = []
    for _, m in upcoming.sort_values(["fecha", "hora"]).iterrows():
        at_home = m["condicion"] == "En casa"
        url, text = _map_link(m)
        cards.append(
            f'<div class="fixture {"home" if at_home else "away"}">'
            f'<div class="head"><span>{escape(m["equipo"])}</span><span>{"🏠 En casa" if at_home else "✈️ Fuera"}</span></div>'
            f'<div class="body"><div class="rival">{escape(m["rival"])}</div>'
            f'<div>🗓️ {_day(m["fecha"])} · <b>{escape(m["hora"])}</b></div><div class="sub">{escape(m["lugar"])}</div>'
            f'<a href="{url}" target="_blank" rel="noopener">{text}</a></div></div>')
    return '<div class="fixtures">' + "".join(cards) + "</div>"


def upcoming_matches(players, matches, upcoming):
    style.html('<div class="title">Próximos partidos y horarios</div>')
    style.html(fixtures(upcoming))


def _age(born, today=None):
    born, today = pd.Timestamp(born), today or pd.Timestamp.today()
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


def targets_page(targets):
    style.html('<div class="title">Jugadores a firmar</div>'
               '<div class="sub">Jugadores de ejemplo, ficticios, hasta que añadamos los vuestros.</div>')
    if targets.empty:
        st.info("Todavía no hay jugadores a firmar.")
        return
    columns = st.columns(3)
    for index, (_, t) in enumerate(targets.iterrows()):
        with columns[index % 3].container(border=True, key=f"card_target_{index}"):
            style.html(f'<div class="player-head"><div class="dorsal">{_age(t["nacimiento"])}</div><div>'
                       f'<div class="name">{escape(t["nombre"])}</div><div class="sub">{t["posicion"].capitalize()} · '
                       f'{t["pierna"].capitalize()} · {escape(t["procedencia"])}</div></div></div>')
            style.html('<span class="badge titular">✅ Fichado</span>' if str(t.get("fichado", "")).upper() == "SI"
                       else '<span class="badge suplente">👀 Ojeado, sin fichar</span>')
            style.html(_attribute_bars(t))


def comparator(players, targets):
    """Un jugador a firmar frente a los nuestros: quién se le parece y qué aportaría."""
    style.html('<div class="title">Comparador</div>')
    if targets.empty:
        st.info("Añade jugadores a firmar para poder compararlos.")
        return
    first, second = st.columns(2)
    target = targets.set_index("nombre", drop=False).loc[first.selectbox("Jugador a firmar", targets["nombre"])]
    teams = data.teams(players)
    own_category = [t for t in teams if t.startswith(target["categoria"])]
    group = second.selectbox("Comparar con", [f"Categoría {target['categoria']}", "Todo el club", *teams])
    if group == "Todo el club":
        pool = players
    else:
        pool = players[players["equipo"].isin(own_category if group.startswith("Categoría") else [group])]
    ours = data.similar_players(target, pool)
    if ours.empty:
        st.info(f"No hay ningún {target['posicion'].lower()} en ese grupo: es un puesto por cubrir.")
        return
    best = ours.iloc[0]
    left, right = st.columns([3, 2], gap="medium")
    with left, st.container(border=True, key="card_compare"):
        figure = radar(target, best, best["nombre"])
        st.plotly_chart(figure, width="stretch", config={"displayModeBar": False})
        gain = target[list(data.ATTRIBUTES)].astype(float) - ours[list(data.ATTRIBUTES)].mean()
        chips = lambda values, kind: "".join(
            f'<span class="chip {kind}">{data.ATTRIBUTES[k]} {v:+.1f}</span>' for k, v in values.items())
        style.html('<div class="section">Lo que nos aportaría (frente a la media de nuestros jugadores en su puesto)</div>'
                   + (chips(gain[gain >= 0.5].sort_values(ascending=False), "good") or "Nada por encima de la media."))
        style.html('<div class="section">En lo que está por debajo</div>'
                   + (chips(gain[gain <= -0.5].sort_values(), "bad") or "Nada destacable."))
    with right:
        style.html(f'<div class="section">Los más parecidos · {target["posicion"].capitalize()}</div>')
        style.html("".join(
            f'<div class="rank{" top" if place == 1 else ""}"><div class="pos">{place}</div>'
            f'<div class="who">{escape(p["nombre"])} <small>· {escape(p["equipo"])}</small>'
            f'<div class="track"><i style="width:{p["parecido"]}%;background:{style.GREEN}"></i></div></div>'
            f'<div class="num"><b>{p["parecido"]}%</b>parecido</div></div>'
            for place, (_, p) in enumerate(ours.head(6).iterrows(), start=1)))


def pending(title):
    style.html(f'<div class="title">{escape(title)}</div>')
    st.info("Esta pantalla es uno de los siguientes pasos.")


def navigation(players, matches, upcoming, targets, youth, club_id):
    """Menú superior: cada sección con su desplegable."""
    team_pages = {}
    for team in data.teams(players):
        team_pages[team] = st.Page(partial(squad, players, matches, upcoming, team, team_pages),
                                   title=team, url_path=_slug(team))
    menu = {
        "": [st.Page(partial(home, players, matches, upcoming, team_pages), title="Inicio",
                     url_path="inicio", default=True, icon=":material/home:")],
        "Equipos": list(team_pages.values()),
        "Informes": [st.Page(partial(reports, players, matches, upcoming, line), title=line,
                             url_path="informes-" + _slug(line)) for line in LINES],
        "Scout": [st.Page(partial(targets_page, targets), title="Jugadores a firmar", url_path="scout"),
                  st.Page(partial(comparator, players, targets), title="Comparador", url_path="comparador"),
                  st.Page(partial(forms.observed_page, club_id), title="Vistos por entrenadores", url_path="vistos")],
        "Análisis de vídeo": [st.Page(partial(pending, "Análisis de vídeo"), title="Vídeos", url_path="video")],
        "Partidos": [st.Page(partial(upcoming_matches, players, matches, upcoming),
                             title="Próximos partidos y horarios", url_path="partidos"),
                     st.Page(partial(forms.send_page, club_id, players), title="Formulario del entrenador",
                             url_path="formulario"),
                     st.Page(partial(forms.inbox_page, club_id, players), title="Partes recibidos",
                             url_path="partes")],
        "Temporada 27-28": [st.Page(partial(planner, players, youth, targets, matches), title="Planificador",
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
