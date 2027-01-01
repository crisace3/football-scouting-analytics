"""Landing screen: one entry per section."""
import streamlit as st

from src.ui import theme

TITLE = "Menú principal"
SECTIONS = [
    ("Centro de mando", "Resumen de la cartera y prioridades."),
    ("Jugadores", "Tu cartera de seguimiento, con filtros y alta de perfiles."),
    ("Base europea", "Jugadores de ligas europeas con datos de partidos."),
    ("Ficha de jugador", "Informe individual, evaluación y dossier."),
    ("Comparador", "Perfiles frente a frente."),
    ("Mapa de talento", "Candidatos por posición sobre el campo."),
    ("Dispersión", "Dos métricas a la vez para detectar perfiles."),
    ("Seguimiento", "Fases de captación de cada jugador."),
    ("Partidos", "Agenda y análisis de partidos."),
    ("Datos y calidad", "Importaciones, fuentes y huecos de información."),
]


def _go(page):
    st.session_state["nav"] = page


def render(records, pipeline_available):
    theme.header("Red privada de captación", TITLE, "Elige una sección. La botonera superior te acompaña en toda la app.")
    for index, (page, text) in enumerate(SECTIONS):
        if index % 3 == 0:  # one row of columns at a time keeps the order on narrow screens
            columns = st.columns(3)
        with columns[index % 3].container(border=True):
            theme.menu_entry(page, text)
            st.button("Entrar", key=f"menu_{index}", on_click=_go, args=(page,), width="stretch")
