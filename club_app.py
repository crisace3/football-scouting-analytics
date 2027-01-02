"""App de clubes: una sola entrada; la clave decide qué se ve."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st

from src.club import access, data, forms, reports, store, style, views

st.set_page_config(page_title="App de clubes", page_icon="⚽", layout="wide")
style.inject()

# El entrenador entra con el enlace de su equipo y solo ve el formulario.
if token := st.query_params.get("parte"):
    forms.coach_page(token)
    st.stop()


def _secret(section):
    try:
        return dict(st.secrets.get(section, {}))
    except Exception:
        return {}


manager_code = str(os.getenv("SCOUTING_APP_PASSWORD") or _secret("app").get("password") or "")
club_codes = {key: str(value) for key, value in _secret("clubs").items()}
if not manager_code:
    st.error("Acceso bloqueado: falta configurar la clave del gestor en Secrets, sección [app].")
    st.stop()

if "club_role" not in st.session_state:
    _, middle, _ = st.columns([1, 1.3, 1])
    with middle:
        st.title("Acceso")
        with st.form("club_login"):
            candidate = st.text_input("Clave de acceso", type="password")
            if st.form_submit_button("Entrar", width="stretch"):
                role = access.identify(candidate, manager_code, club_codes)
                if role and (role == access.MANAGER or role in data.clubs()):
                    st.session_state["club_role"] = role
                    st.rerun()
                else:
                    st.error("Clave incorrecta.")
    st.stop()


def _log_out():
    st.session_state.clear()


def _open_club(club_id):
    for key in list(st.session_state):
        if key != "club_role":
            del st.session_state[key]
    st.session_state["viewing_club"] = club_id


def _back_to_panel():
    _open_club(None)


role = st.session_state["club_role"]
is_manager = role == access.MANAGER
# Un club solo puede ver el suyo: su identificador sale de la clave, nunca de la pantalla.
club_id = st.session_state.get("viewing_club") if is_manager else role
clubs = data.clubs()

if club_id:
    players, matches, upcoming = st.cache_data(data.load)(club_id)
    if store.configured():
        try:
            players, matches = reports.merge(players, matches, store.reports(club_id, "aprobado"))
        except Exception:
            st.warning("No se han podido leer los partes aprobados.")
    menu = views.navigation(players, matches, upcoming, data.load_targets(club_id), data.load_youth(club_id), club_id)

top, share, leave = st.columns([8, 1.3, 1.3], vertical_alignment="center")
with top:
    if club_id:
        views.club_bar(clubs[club_id])
    else:
        style.html('<div class="title">Panel de gestor</div>')
with share.popover("Compartir", icon=":material/share:", width="stretch"):
    st.caption("Enlace de la app. La clave de acceso no va incluida.")
    st.code(forms.APP_URL, language=None)
with leave:
    st.button("Cerrar sesión", key="logout", icon=":material/power_settings_new:", width="stretch", on_click=_log_out)
    if is_manager and club_id:
        st.button("← Mi panel", key="back", type="tertiary", width="stretch", on_click=_back_to_panel)

if not club_id:
    views.manager_panel(clubs, club_codes, _open_club)
    st.stop()

menu.run()
