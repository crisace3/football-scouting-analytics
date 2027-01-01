import pandas as pd
import streamlit as st

from src import db
from src.analytics import (CONFIDENCE_LABELS, OUTSIDE_EUROPE, PRIORITY_LABELS, TOP_FIVE, position_label)
from src.ui import theme
from src.views.common import csv_button, flash, open_profile

POSITION_CODES = ["POR", "DFC", "LD", "LI", "MC", "MCD", "MP", "ED", "EI", "DC", "Otro"]


def add_form(expanded):
    with st.expander("Añadir jugador", expanded=expanded):
        with st.form("new_player", clear_on_submit=False):
            a, b, c = st.columns(3)
            name = a.text_input("Nombre *")
            team = b.text_input("Equipo")
            position = c.selectbox("Posición", POSITION_CODES)
            d, e, f = st.columns(3)
            age = d.number_input("Edad", min_value=18, max_value=25, value=20)
            foot = e.selectbox("Pierna dominante", ["Derecha", "Izquierda", "Ambas", "Desconocida"])
            competition = f.text_input("Competición")
            notes = st.text_area("Notas")
            if st.form_submit_button("Guardar jugador"):
                if not name.strip():
                    st.error("El nombre es obligatorio.")
                else:
                    try:
                        db.add_player(name.strip(), team.strip(), position, int(age), foot, competition.strip(), notes.strip())
                        flash("Jugador guardado.")
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))


def render(records, pipeline_available):
    theme.header("Base de datos", "Buscador de jugadores", "Filtra, ordena y abre la ficha de cualquier perfil.")
    add_form(expanded=not records)
    if not records:
        return

    a, b, c, d = st.columns(4)
    search = a.text_input("Nombre o equipo", key="f_search")
    positions = b.multiselect("Posición", sorted({r["position"] for r in records if r.get("position")}), format_func=position_label, key="f_pos", placeholder="Todas")
    competitions = c.multiselect("Competición", sorted({r["competition"] for r in records if r.get("competition")}), key="f_comp", placeholder="Todas")
    priorities = d.multiselect("Prioridad", list(PRIORITY_LABELS), format_func=PRIORITY_LABELS.get, key="f_prio", placeholder="Todas")
    e, f, g, h = st.columns(4)
    oldest = max([25, *(r["age"] for r in records if r.get("age"))])
    ages = e.slider("Edad", 18, oldest, (18, oldest), key="f_age")
    minutes = f.number_input("Minutos mínimos", min_value=0, step=90, value=0, key="f_min")
    scope = g.selectbox("Ámbito", ["Todos", "Ligas objetivo", "Top 5", "Fuera de Europa"], key="f_scope")
    observed = h.selectbox("Observación propia", ["Todos", "Evaluados", "Sin evaluar"], key="f_obs")

    def keep(r):
        comp = r.get("competition")
        return ((not search or search.casefold() in f'{r["name"]} {r.get("team") or ""}'.casefold())
                and (not positions or r.get("position") in positions)
                and (not competitions or comp in competitions)
                and (not priorities or r["priority"] in priorities)
                and (r.get("age") is None or ages[0] <= r["age"] <= ages[1])
                and (not minutes or (r.get("minutes") or 0) >= minutes)
                and (scope == "Todos" or (scope == "Top 5" and comp in TOP_FIVE)
                     or (scope == "Fuera de Europa" and comp in OUTSIDE_EUROPE)
                     or (scope == "Ligas objetivo" and comp not in TOP_FIVE | OUTSIDE_EUROPE))
                and (observed == "Todos" or (observed == "Evaluados") == bool(r["overall"])))

    found = [r for r in records if keep(r)]
    st.caption(f"{len(found)} de {len(records)} jugadores. Selecciona una fila para abrir su ficha.")
    if not found:
        theme.note("Ningún jugador cumple todos los filtros.")
        return
    frame = pd.DataFrame([{
        "Jugador": r["name"], "Posición": r.get("position"), "Equipo": r.get("team"), "Competición": r.get("competition"),
        "Edad": r.get("age"), "Pie": r.get("foot"), "Rol": r["role"], "Índice": r["index"], "Matriz": r["matrix"],
        "Min": r.get("minutes"), "PJ": r.get("appearances"), "G": r.get("goals"), "A": r.get("assists"),
        "G+A/90": r.get("ga90"), "Observación": r["overall"], "Prioridad": PRIORITY_LABELS.get(r["priority"]),
        "Confianza": CONFIDENCE_LABELS.get(r["confidence"]), "Cobertura": r["coverage"],
    } for r in found])
    event = st.dataframe(frame, width="stretch", hide_index=True, height=520, on_select="rerun", selection_mode="single-row", column_config={
        "Índice": st.column_config.ProgressColumn("Índice", min_value=0, max_value=10, format="%.2f"),
        "Matriz": st.column_config.NumberColumn("Matriz", format="%.2f"),
        "G+A/90": st.column_config.NumberColumn("G+A/90", format="%.2f"),
        "Cobertura": st.column_config.NumberColumn("Cobertura", format="%d%%"),
    }, placeholder="—")
    rows = event.selection.rows
    left, right = st.columns([1, 1])
    if rows and rows[0] < len(found):
        chosen = found[rows[0]]
        left.button(f'Abrir ficha de {chosen["name"]}', on_click=open_profile, args=(chosen["id"],), key="db_open")
    with right:
        csv_button("Exportar selección (CSV)", frame, "scouting_jugadores.csv")
