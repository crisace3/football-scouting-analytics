"""Pitch map and scatter analysis."""
import pandas as pd
import streamlit as st

from src.analytics import METRICS, position_label, ranking
from src.ui import charts, theme
from src.views.common import open_profile, player_label

RANK_BY = {"index": "Índice de producción", "matrix": "Matriz de rol", "overall": "Observación propia", "minutes": "Minutos"}
AXES = {**METRICS, "age": "Edad", "index": "Índice de producción", "matrix": "Matriz de rol"}


def _filters(records, key):
    a, b = st.columns(2)
    competitions = a.multiselect("Competición", sorted({r["competition"] for r in records if r.get("competition")}), key=f"{key}_comp", placeholder="Todas")
    max_age = b.slider("Edad máxima", 18, 25, 25, key=f"{key}_age")
    return [r for r in records if (not competitions or r.get("competition") in competitions) and (r.get("age") or 0) <= max_age]


def render_map(records, pipeline_available):
    theme.header("Mercado", "Mapa de talento", "Los tres mejores por demarcación según el criterio que elijas.")
    key = st.radio("Ordenar por", list(RANK_BY), format_func=RANK_BY.get, horizontal=True, key="map_rank")
    pool = _filters(records, "map")
    digits = 0 if key == "minutes" else 2
    slots = {code: [(r["name"], f"{r[key]:.{digits}f}") for r in ranking(pool, key, position=code, limit=3)]
             for code in theme.PITCH_SPOTS}
    theme.pitch(slots)
    theme.section("Ranking por posición")
    codes = [c for c in theme.PITCH_SPOTS if any(r.get("position") == c for r in pool)]
    if not codes:
        theme.note("No hay jugadores con estos filtros.")
        return
    code = st.selectbox("Posición", codes, format_func=position_label, key="map_pos")
    ranked = ranking(pool, key, position=code)
    if not ranked:
        theme.note("Nadie de esta posición tiene todavía un valor para este criterio.")
        return
    st.dataframe(pd.DataFrame([{"#": i + 1, "Jugador": r["name"], "Equipo": r.get("team"), "Edad": r.get("age"),
                                RANK_BY[key]: r[key], "Minutos": r.get("minutes")} for i, r in enumerate(ranked)]),
                 width="stretch", hide_index=True)
    a, b = st.columns([3, 1])
    chosen = a.selectbox("Abrir ficha", ranked, format_func=player_label, key="map_pick", label_visibility="collapsed")
    b.button("Abrir ficha", on_click=open_profile, args=(chosen["id"],), key="map_open", width="stretch")


def render_scatter(records, pipeline_available):
    theme.header("Analítica", "Dispersión", "Cruza dos métricas para localizar perfiles fuera de la media.")
    keys = list(AXES)
    a, b, c, d = st.columns(4)
    x = a.selectbox("Eje horizontal", keys, index=keys.index("assists90"), format_func=AXES.get)
    y = b.selectbox("Eje vertical", keys, index=keys.index("goals90"), format_func=AXES.get)
    codes = sorted({r["position"] for r in records if r.get("position")})
    positions = c.multiselect("Posición", codes, format_func=position_label, key="sc_pos", placeholder="Todas")
    minimum = d.number_input("Minutos mínimos", min_value=0, value=450, step=90)
    pool = [r for r in _filters(records, "sc") if (not positions or r.get("position") in positions)
            and (r.get("minutes") or 0) >= minimum and r.get(x) is not None and r.get(y) is not None]
    if len(pool) < 2:
        theme.note("No hay suficientes jugadores con datos para este cruce.")
        return
    rows = [{"x": r[x], "y": r[y], "name": r["name"],
             "hover": f'<b>{r["name"]}</b><br>{position_label(r.get("position"))} · {r.get("team") or ""}<br>{AXES[x]}: {r[x]:.2f}<br>{AXES[y]}: {r[y]:.2f}'}
            for r in pool]
    frame = pd.DataFrame(rows)
    st.plotly_chart(charts.scatter(rows, AXES[x], AXES[y], frame["x"].median(), frame["y"].median()), width="stretch")
    st.caption(f"{len(pool)} jugadores. Las líneas marcan la mediana de la muestra. No se ajusta por nivel de liga.")
