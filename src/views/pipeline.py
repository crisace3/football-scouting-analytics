import streamlit as st

from src import db
from src.ui import theme
from src.views.common import csv_button, flash, open_profile, player_label


def render(records, pipeline_available):
    theme.header("Captación", "Seguimiento", "El recorrido de cada objetivo, desde que se identifica hasta la recomendación.")
    if not pipeline_available:
        theme.note("Falta la tabla player_pipeline en Supabase. Ejecuta la migración incluida en supabase/migrations.")
        return
    tracked = [r for r in records if r["stage"]]
    theme.kpis([(label, sum(1 for r in tracked if r["stage"] == key), "") for key, label in db.PIPELINE_STAGES.items()])

    theme.section("Añadir objetivo")
    free = sorted((r for r in records if not r["stage"]), key=lambda r: (r["priority"] != "priority_watch", -(r["index"] or 0), r["name"]))
    if free:
        with st.form("pipeline_add", clear_on_submit=True):
            a, b = st.columns([2, 3])
            chosen = a.selectbox("Jugador", free, format_func=player_label)
            note = b.text_input("Nota inicial")
            if st.form_submit_button("Añadir a seguimiento"):
                db.set_pipeline(chosen["id"], "identificado", note)
                flash(f'{chosen["name"]} añadido al seguimiento.')
                st.rerun()

    if not tracked:
        theme.note("Aún no hay objetivos. Añade el primero arriba o desde su ficha.")
        return
    for key, label in db.PIPELINE_STAGES.items():
        group = [r for r in tracked if r["stage"] == key]
        if not group:
            continue
        theme.section(f"{label} · {len(group)}")
        theme.cards(group)
        for r in group:
            with st.expander(f'Gestionar · {r["name"]}'):
                stages = list(db.PIPELINE_STAGES)
                with st.form(f'move_{r["id"]}'):
                    stage = st.selectbox("Fase", stages, index=stages.index(key), format_func=db.PIPELINE_STAGES.get)
                    note = st.text_area("Nota del analista", value=r["stage_note"])
                    if st.form_submit_button("Guardar"):
                        db.set_pipeline(r["id"], stage, note)
                        flash("Seguimiento actualizado.")
                        st.rerun()
                a, b = st.columns(2)
                a.button("Abrir ficha", key=f'pl_open_{r["id"]}', on_click=open_profile, args=(r["id"],))
                if b.button("Quitar", key=f'pl_del_{r["id"]}'):
                    db.remove_pipeline(r["id"])
                    flash("Jugador retirado del seguimiento.")
                    st.rerun()
    csv_button("Exportar seguimiento (CSV)", [{"Jugador": r["name"], "Fase": db.PIPELINE_STAGES[r["stage"]], "Nota": r["stage_note"]} for r in tracked], "seguimiento.csv")
