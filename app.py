"""Scouting Intelligence: private recruitment workspace."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st

from src.auth import verify_app_password
from src.db import init_db
from src.ui import theme
from src.views import compare, dashboard, data_admin, database, directory, home, market, matches, pipeline, profile
from src.views.common import load, show_flash

PAGES = {
    home.TITLE: home.render,
    "Centro de mando": dashboard.render,
    "Jugadores": database.render,
    "Base europea": directory.render,
    "Ficha de jugador": profile.render,
    "Comparador": compare.render,
    "Mapa de talento": market.render_map,
    "Dispersión": market.render_scatter,
    "Seguimiento": pipeline.render,
    "Partidos": matches.render,
    "Datos y calidad": data_admin.render,
}

st.set_page_config(page_title="Scouting Intelligence", page_icon="◆", layout="wide")
theme.inject()


def _app_password():
    configured = os.getenv("SCOUTING_APP_PASSWORD", "")
    try:
        configured = configured or st.secrets.get("app", {}).get("password", "")
    except Exception:
        pass
    return str(configured or "")


expected_password = _app_password()
if not expected_password:
    st.error("Acceso bloqueado: falta configurar la contraseña privada de la aplicación.")
    st.markdown(
        "En Streamlit Cloud → Settings → Secrets, añade una sección [app] "
        "con password = \"TU_CONTRASEÑA_LARGA_Y_UNICA\". "
        "No reutilices la clave de Supabase como contraseña."
    )
    st.stop()

if not st.session_state.get("scouting_authenticated", False):
    _, middle, _ = st.columns([1, 1.3, 1])
    with middle:
        theme.header("Red privada de captación", "Scouting Intelligence", "Acceso restringido a personal autorizado.")
        with st.form("scouting_login"):
            candidate = st.text_input("Contraseña de acceso", type="password")
            if st.form_submit_button("Acceder", width="stretch"):
                if verify_app_password(candidate, expected_password):
                    st.session_state["scouting_authenticated"] = True
                    st.rerun()
                else:
                    st.error("Contraseña incorrecta.")
    st.stop()

init_db()
with st.container(key="topbar"):
    brand_column, exit_column = st.columns([6, 1], vertical_alignment="center")
    with brand_column:
        theme.brand()
    if exit_column.button("Cerrar sesión", width="stretch"):
        st.session_state["scouting_authenticated"] = False
        st.rerun()
    page = st.radio("Navegación", list(PAGES), key="nav", horizontal=True, label_visibility="collapsed")

records, pipeline_available = load()
show_flash()
PAGES[page](records, pipeline_available)

updated = max((str(r["report"].get("updated_at") or "")[:10] for r in records), default="")
theme.footer("/".join(reversed(updated.split("-"))) if updated else "")
