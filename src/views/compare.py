import pandas as pd
import streamlit as st

from src import db
from src.analytics import CONFIDENCE_LABELS, METRICS, PRIORITY_LABELS, metrics_for, percentiles
from src.scoring import CATEGORY_FIELDS
from src.ui import charts, theme
from src.views.common import csv_button, player_label


def render(records, pipeline_available):
    theme.header("Decisión", "Comparador", "Hasta cuatro perfiles, lado a lado.")
    if len(records) < 2:
        theme.note("Registra al menos dos jugadores para comparar.")
        return
    by_id = {r["id"]: r for r in records}
    best = sorted(records, key=lambda r: -(r["index"] or 0))
    first = best[0]
    second = next((r for r in best[1:] if r.get("position") == first.get("position")), best[1])
    ids = st.multiselect("Jugadores", list(by_id), default=[first["id"], second["id"]], max_selections=4, placeholder="Elige jugadores",
                         format_func=lambda i: player_label(by_id[i]), key="compare_ids")
    chosen = [by_id[i] for i in ids]
    if len(chosen) < 2:
        theme.note("Selecciona al menos dos jugadores.")
        return
    theme.cards(chosen)

    keeper = {r.get("position") == "POR" for r in chosen}
    theme.section("Producción por percentil")
    if len(keeper) > 1:
        theme.note("Porteros y jugadores de campo no comparten métricas: compara perfiles del mismo tipo.")
    else:
        keys = metrics_for(chosen[0].get("position"))
        series = []
        for r in chosen:
            pct = percentiles(records, r)
            series.append((r["name"], [pct[k][1] for k in keys]))
        if any(v is not None for _, values in series for v in values):
            st.plotly_chart(charts.radar([METRICS[k] for k in keys], series, 100, 460), width="stretch")
            st.caption("Cada jugador se compara con su propia posición. Un valor sin muestra se dibuja en cero; revísalo en la tabla.")

    criteria = [(r.get("report") or {}).get("criterion_scores") or {} for r in chosen]
    shared = [name for name in criteria[0] if all(name in c for c in criteria[1:])]
    if len(shared) >= 3:
        theme.section("Matriz de rol · estimación de escritorio")
        st.plotly_chart(charts.radar(shared, [(r["name"], [c[name].get("score") for name in shared])
                                              for r, c in zip(chosen, criteria)], 10, 460), width="stretch")

    latest = [(db.get_evaluations(r["id"]) or [{}])[0] for r in chosen]
    rows = []
    add = lambda label, values: rows.append({"Indicador": label, **{r["name"]: ("—" if v is None or v == "" else str(v)) for r, v in zip(chosen, values)}})
    for label, key in (("Equipo", "team"), ("Competición", "competition"), ("Edad", "age"), ("Pie", "foot"), ("Rol", "role"),
                       ("Índice de producción", "index"), ("Matriz de rol", "matrix"), ("Minutos", "minutes"),
                       ("Partidos", "appearances"), ("Goles", "goals"), ("Asistencias", "assists")):
        add(label, [r.get(key) for r in chosen])
    for key in sorted({k for r in chosen for k in metrics_for(r.get("position"))} - {"minutes"}):
        add(METRICS[key], [None if r.get(key) is None else round(r[key], 2) for r in chosen])
    add("Prioridad", [PRIORITY_LABELS.get(r["priority"]) for r in chosen])
    add("Confianza", [CONFIDENCE_LABELS.get(r["confidence"]) for r in chosen])
    for field, label in CATEGORY_FIELDS.items():
        add(f"Observación · {label}", [e.get(field) for e in latest])
    add("Observación · Global", [e.get("overall") for e in latest])
    theme.section("Tabla comparativa")
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    csv_button("Exportar comparativa (CSV)", rows, "comparativa.csv")

    theme.section("Fortalezas y aspectos a validar")
    for column, r in zip(st.columns(len(chosen)), chosen):
        with column:
            st.markdown(f'#### {r["name"]}')
            theme.bullet_list((r.get("report") or {}).get("strengths"))
            theme.bullet_list((r.get("report") or {}).get("development_priorities"))
