import pandas as pd
import streamlit as st

from src import db
from src.ui import theme
from src.views.common import flash


def render(records, pipeline_available):
    theme.header("Campo", "Partidos y observaciones", "El registro de lo que has visto.")
    with st.form("new_match"):
        a, b, c = st.columns(3)
        day = a.date_input("Fecha")
        opponent = b.text_input("Rival *")
        competition = c.text_input("Competición")
        d, e, f = st.columns(3)
        own_team = d.text_input("Equipo observado")
        result = e.text_input("Resultado (ej. 2-1)")
        phase = f.selectbox("Fase / contexto", ["General", "Ataque", "Defensa", "Transición ofensiva", "Transición defensiva", "ABP"])
        notes = st.text_area("Observaciones tácticas")
        if st.form_submit_button("Guardar partido"):
            if not opponent.strip():
                st.error("El rival es obligatorio.")
            else:
                db.add_match(str(day), opponent.strip(), competition.strip(), own_team.strip(), result.strip(), phase, notes.strip())
                flash("Partido guardado.")
                st.rerun()
    matches = db.list_matches()
    theme.section("Historial")
    if not matches:
        theme.note("Todavía no hay partidos registrados.")
        return
    st.dataframe(pd.DataFrame(matches).rename(columns={"match_date": "Fecha", "opponent": "Rival", "competition": "Competición",
                                                       "own_team": "Equipo observado", "result": "Resultado", "phase": "Fase",
                                                       "notes": "Observaciones", "created_at": "Registrado", "id": "ID"}),
                 width="stretch", hide_index=True)
