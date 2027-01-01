"""App de clubes: entrada del coordinador."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st

from src.auth import verify_app_password
from src.club import data, views

st.set_page_config(page_title="App de clubes", page_icon="⚽", layout="wide")


def _app_password():
    configured = os.getenv("SCOUTING_APP_PASSWORD", "")
    try:
        configured = configured or st.secrets.get("app", {}).get("password", "")
    except Exception:
        pass
    return str(configured or "")


expected = _app_password()
if not expected:
    st.error("Acceso bloqueado: falta configurar la contraseña en Secrets, sección [app].")
    st.stop()

if not st.session_state.get("club_authenticated", False):
    _, middle, _ = st.columns([1, 1.3, 1])
    with middle:
        st.title("Acceso del club")
        with st.form("club_login"):
            candidate = st.text_input("Contraseña de acceso", type="password")
            if st.form_submit_button("Entrar", width="stretch"):
                if verify_app_password(candidate, expected):
                    st.session_state["club_authenticated"] = True
                    st.rerun()
                else:
                    st.error("Contraseña incorrecta.")
    st.stop()

views.header(data.CLUB)
page = st.radio("Menú", list(views.PAGES), key="nav_club", horizontal=True, label_visibility="collapsed")
st.divider()
views.PAGES[page](*st.cache_data(data.load)())
