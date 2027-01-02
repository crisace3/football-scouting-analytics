"""Formulario de partido del entrenador y su revisión por el coordinador."""
from html import escape
from urllib.parse import quote

import pandas as pd
import streamlit as st

from src.club import data, reports, store, style

APP_URL = "https://clubapppy-ldbnk7oso8n7zgmbspntg9.streamlit.app"
STARTERS, SUBS, RIVALS = 11, 10, 3
POSITIONS = ["Portero", "Lateral", "Central", "Mediocentro", "Mediapunta", "Extremo", "Delantero"]
NOT_READY = ("Falta conectar la base de datos: copia la sección [supabase] en los Secrets de esta app. "
             "Hasta entonces los partes no se pueden guardar.")


def _player_row(names, label, key, minutes):
    """Una casilla: jugador y, al lado, sus cifras."""
    with st.container(key=f"row_{key}"):
        columns = st.columns([3, 1, 1, 1, 1, 1], vertical_alignment="bottom")
        player = columns[0].selectbox(label, list(names), index=None, placeholder="Elegir jugador",
                                      format_func=names.get, key=f"{key}_id")
        limits = (("minutos", "Min", 90, minutes), ("goles", "Goles", 20, 0), ("asistencias", "Asist", 20, 0),
                  ("amarillas", "Amar", 2, 0), ("rojas", "Roja", 1, 0))
        row = {field: int(column.number_input(title, 0, top, start, key=f"{key}_{field}"))
               for column, (field, title, top, start) in zip(columns[1:], limits)}
    row["id"] = player
    return row


def match_form(link, players, matches, upcoming):
    """El formulario. Solo muestra los nombres y dorsales de su equipo."""
    team = link["team"]
    squad = players[players["equipo"] == team].sort_values("dorsal")
    names = {p.id: f"{p.dorsal} · {p.nombre}" for p in squad.itertuples()}
    played = matches[matches["equipo"] == team]["jornada"]
    following = upcoming[upcoming["equipo"] == team].sort_values("fecha")
    version = st.session_state.get("form_version", 0)
    with st.form(f"match_{version}", enter_to_submit=False):
        style.html('<div class="section">El partido</div>')
        first, second, third = st.columns([1, 3, 2])
        jornada = first.number_input("Jornada", 1, 60, int(played.max()) + 1 if len(played) else 1,
                                     key=f"jornada_{version}")
        rival = second.text_input("Rival", following.iloc[0]["rival"] if len(following) else "", max_chars=80,
                                  key=f"rival_{version}")
        condicion = third.selectbox("Dónde", ["En casa", "Fuera"], key=f"condicion_{version}",
                                    index=int(len(following) > 0 and following.iloc[0]["condicion"] != "En casa"))
        first, second, third = st.columns([1, 1, 3])
        goals_for = first.number_input("Goles nuestros", 0, 99, 0, key=f"for_{version}")
        goals_against = second.number_input("Goles rival", 0, 99, 0, key=f"against_{version}")
        coach = third.text_input("Entrenador/a", max_chars=80, key=f"coach_name_{version}")

        style.html(f'<div class="section">Titulares ({STARTERS})</div>')
        starters = [_player_row(names, f"Titular {i + 1}", f"t{i}_{version}", 90) for i in range(STARTERS)]
        style.html(f'<div class="section">Suplentes (hasta {SUBS})</div>')
        subs = [_player_row(names, f"Suplente {i + 1}", f"s{i}_{version}", 0) for i in range(SUBS)]

        style.html(f'<div class="section">{RIVALS} jugadores del rival que te hayan gustado</div>')
        rivals = []
        for i in range(RIVALS):
            name, position, shirt = st.columns([3, 2, 1])
            rivals.append({
                "name": name.text_input(f"Nombre {i + 1}", max_chars=80, key=f"r{i}_name_{version}").strip(),
                "position": position.selectbox(f"Posición {i + 1}", POSITIONS, index=None, placeholder="—",
                                               key=f"r{i}_pos_{version}") or "",
                "shirt": shirt.number_input(f"Dorsal {i + 1}", 1, 99, None, key=f"r{i}_shirt_{version}"),
                "comment": st.text_input(f"Por qué te ha gustado {i + 1}", max_chars=200,
                                         key=f"r{i}_why_{version}").strip(),
            })
        sent = st.form_submit_button("Enviar parte", type="primary", width="stretch")
    if not sent:
        return
    errors = reports.validate(starters, subs, goals_for)
    if not rival.strip():
        errors.insert(0, "Falta el nombre del rival.")
    if errors:
        for error in errors:
            st.error(error)
        return
    report = {"club_id": link["club_id"], "team": team, "jornada": int(jornada), "rival": rival.strip(),
              "condicion": condicion, "goals_for": int(goals_for), "goals_against": int(goals_against),
              "coach": coach.strip(), "lineup": reports.lineup(starters, subs), "status": "pendiente"}
    observed = [{**p, "shirt": int(p["shirt"]) if p["shirt"] else None} for p in rivals if p["name"]]
    try:
        store.add_report(report, observed)
    except Exception:
        st.error("No se ha podido guardar. Tus datos siguen en pantalla: inténtalo de nuevo.")
        return
    st.session_state["form_sent"] = True
    st.rerun()


@st.cache_resource
def _failed_pins():
    """Intentos fallidos por enlace, compartidos entre visitas: recargar no los borra."""
    return {}


def coach_page(token):
    """Lo único que ve quien entra con el enlace."""
    link = None
    if store.configured():
        try:
            link = store.find_link(token)
        except Exception:
            st.error("No se puede abrir el formulario ahora. Prueba en unos minutos.")
            return
    if not link or link["club_id"] not in data.clubs():
        st.error("Este enlace no es válido o se ha anulado. Pide otro a tu coordinador.")
        return
    club = data.clubs()[link["club_id"]]
    style.html(f'<div class="title">Parte de partido · {escape(link["team"])}</div>'
               f'<div class="sub">{escape(club["name"])} · solo lo verá el coordinador</div>')
    unlocked = f"pin_ok_{token}"
    if not st.session_state.get(unlocked):
        tries = _failed_pins().get(token, 0)
        if tries >= 10:
            st.error("Demasiados intentos. Pide a tu coordinador un enlace nuevo.")
            return
        with st.form("pin"):
            pin = st.text_input("PIN del equipo", max_chars=4, type="password")
            if st.form_submit_button("Continuar", width="stretch"):
                if pin == link["pin"]:
                    st.session_state[unlocked] = True
                    st.rerun()
                _failed_pins()[token] = tries + 1
                st.error("PIN incorrecto.")
        return
    if st.session_state.get("form_sent"):
        st.success("Parte enviado. El coordinador lo revisará. ¡Gracias!")
        if st.button("Enviar otro partido"):
            st.session_state["form_sent"] = False
            st.session_state["form_version"] = st.session_state.get("form_version", 0) + 1
            st.rerun()
        return
    match_form(link, *data.load(link["club_id"]))


# --- Coordinador -----------------------------------------------------------

def send_page(club_id, players):
    style.html('<div class="title">Formulario del entrenador</div>'
               '<div class="sub">Cada equipo tiene su enlace y su PIN. El entrenador no necesita cuenta.</div>')
    if not store.configured():
        st.warning(NOT_READY)
        return
    teams = data.teams(players)
    team = st.selectbox("Equipo", teams, key="form_team",
                        index=teams.index("Juvenil A") if "Juvenil A" in teams else 0)
    try:
        link = store.active_link(club_id, team)
        if not link:
            if st.button("Crear enlace", key="create_link", type="primary"):
                store.new_link(club_id, team)
                st.rerun()
            return
        url = f"{APP_URL}/?parte={link['token']}"
        with st.container(border=True, key="card_link"):
            style.html('<div class="section">Enlace del equipo</div>')
            st.code(url, language=None, wrap_lines=True)
            style.html(f'<div class="section">PIN</div><div class="title">{escape(link["pin"])}</div>')
            message = f"Parte de partido del {team}: {url} (el PIN te lo paso aparte)"
            first, second, third = st.columns(3)
            first.link_button("Enviar por WhatsApp", f"https://wa.me/?text={quote(message)}", width="stretch")
            second.link_button("Abrir formulario", url, width="stretch")
            if third.button("Anular y crear otro", key="renew_link", width="stretch"):
                store.new_link(club_id, team)
                st.rerun()
    except Exception:
        st.error("No se ha podido conectar con la base de datos.")


def _lineup_table(report, players):
    names = players.set_index("id")["nombre"]
    table = pd.DataFrame(report["lineup"])
    table.insert(0, "Jugador", table["id"].map(names))
    table["convocatoria"] = table["convocatoria"].str.capitalize()
    return table.drop(columns="id").rename(columns={"convocatoria": "Convocatoria", **data.STATS})


def inbox_page(club_id, players):
    style.html('<div class="title">Partes recibidos</div>'
               '<div class="sub">Solo cuentan en las estadísticas cuando los apruebas.</div>')
    if not store.configured():
        st.warning(NOT_READY)
        return
    try:
        pending, approved = store.reports(club_id, "pendiente"), store.reports(club_id, "aprobado")
    except Exception:
        st.error("No se ha podido conectar con la base de datos.")
        return
    if not pending:
        st.info("No hay partes pendientes.")
    for report in pending:
        with st.container(border=True, key=f"card_report_{report['id']}"):
            st.markdown(f"**{report['team']} · jornada {report['jornada']}** · {report['condicion']} · "
                        f"{report['goals_for']}-{report['goals_against']}")
            st.text(f"Rival: {report['rival']} · Entrenador/a: {report['coach'] or 'sin indicar'}")
            st.dataframe(_lineup_table(report, players), hide_index=True, width="stretch")
            first, second = st.columns(2)
            first.button("Aprobar", key=f"ok_{report['id']}", type="primary", width="stretch",
                         on_click=store.set_status, args=(club_id, report["id"], "aprobado"))
            second.button("Descartar", key=f"no_{report['id']}", width="stretch",
                          on_click=store.set_status, args=(club_id, report["id"], "descartado"))
    if approved:
        style.html(f'<div class="section">Aprobados ({len(approved)})</div>')
        for report in reversed(approved):
            st.text(f"{report['team']} · J{report['jornada']} · {report['rival']} · "
                    f"{report['goals_for']}-{report['goals_against']}")


def observed_page(club_id):
    style.html('<div class="title">Vistos por entrenadores</div>'
               '<div class="sub">Rivales que les han gustado, enviados desde el formulario.</div>')
    if not store.configured():
        st.warning(NOT_READY)
        return
    try:
        rows = store.observed(club_id)
    except Exception:
        st.error("No se ha podido conectar con la base de datos.")
        return
    if not rows:
        st.info("Todavía no hay ninguno.")
        return
    table = pd.DataFrame(rows)[["name", "position", "shirt", "rival", "team", "comment", "created_at"]]
    table["created_at"] = table["created_at"].astype(str).str[:10]
    table.columns = ["Jugador", "Posición", "Dorsal", "Equipo rival", "Visto por", "Comentario", "Fecha"]
    st.dataframe(table, hide_index=True, width="stretch")
