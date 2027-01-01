"""European directory: a large read-only base built from match sheets, separate from the shortlist."""
import pandas as pd
import streamlit as st

from src import db
from src.analytics import position_label
from src.ui import theme
from src.views.common import csv_button

SHOWN = 1000
INDEX_LABELS = {
    "idx_titularidad": "Minutos sobre los posibles", "idx_gol": "Gol por 90", "idx_asistencia": "Asistencia por 90",
    "idx_tiro": "Tiros por 90", "idx_punteria": "Tiros a puerta (%)", "idx_faltas_recibidas": "Faltas recibidas por 90",
    "idx_disciplina": "Disciplina", "idx_paradas": "Paradas (%)", "idx_goles_encajados": "Goles encajados por 90",
}
ORDER = {"Minutos": "minutos_liga", "Goles": "goles_liga", "Asistencias": "asistencias_liga", "Nombre": "nombre"}


@st.cache_data(ttl=3600, show_spinner="Cargando la base europea…")
def _read(source):
    """``source`` only separates cache entries between databases."""
    return pd.DataFrame(db.list_directory(), columns=db.DIRECTORY_COLUMNS)


def _text(value):
    """Missing text arrives as None or NaN depending on the database and pandas version."""
    return value if isinstance(value, str) else ""


def _date(value):
    return "/".join(reversed(str(value)[:10].split("-"))) if isinstance(value, str) and value else "—"


def _number(value, suffix=""):
    return "—" if pd.isna(value) else f"{int(value)}{suffix}"


def _detail(row):
    theme.section(row["nombre"])
    born, foot = _text(row["fecha_nacimiento"]), _text(row["pie"])
    meta = [position_label(row["posicion"]), row["equipo"], _text(row["liga"]) or "Sin liga cubierta",
            f'{_number(row["edad"])} años' if not pd.isna(row["edad"]) else "Edad sin confirmar",
            f"Nacido el {_date(born)}" if born else None,
            f"Pie: {foot}" if foot else None]
    st.caption(" · ".join(str(m) for m in meta if m))
    theme.kpis([("Partidos", _number(row["partidos_liga"]), "en liga"),
                ("Titular", _number(row["titularidades_liga"]), "en liga"),
                ("Minutos", _number(row["minutos_liga"]), f'{_number(row["minutos_total"])} en total'),
                ("Goles", _number(row["goles_liga"]), f'{_number(row["goles_total"])} en total'),
                ("Asistencias", _number(row["asistencias_liga"]), f'{_number(row["asistencias_total"])} en total')])
    rows = [(label, f"{row[key]:.1f}", row[key] * 10, "") for key, label in INDEX_LABELS.items() if not pd.isna(row[key])]
    if rows:
        theme.bars(rows)
        theme.note("Índices de 1 a 10: posición del jugador frente a los de su demarcación y su liga con 450 minutos o más. "
                   "No miden velocidad, técnica ni físico: no hay una fuente abierta que lo haga.")
    else:
        theme.note("Sin índices: hacen falta 450 minutos de liga y diez jugadores comparables.")
    theme.note(f'Fecha de nacimiento: {row["comprobacion_fecha"]}. Estadísticas: {row["comprobacion_estadisticas"]}. '
               f'Último partido registrado: {_date(row["ultimo_partido"])}.')
    st.link_button("Ver fuente del jugador", row["fuente_estadisticas"])


def render(records, pipeline_available):
    try:
        data = _read(f"{db.is_supabase_configured()}:{db.DB_PATH}")
    except Exception:
        theme.header("Base europea", "Jugadores de ligas europeas")
        theme.note("La base europea todavía no está disponible en esta base de datos.")
        return
    latest = data["ultimo_partido"].dropna().max() if len(data) else ""
    theme.header("Base europea", "Jugadores de ligas europeas",
                 f"Partidos registrados hasta el {_date(latest)}." if latest else "Sin jugadores cargados.")
    if data.empty:
        theme.note("La base europea está vacía.")
        return
    theme.kpis([("Jugadores", f"{len(data):,}".replace(",", "."), "con minutos esta temporada"),
                ("Clubes", str(data["equipo"].nunique()), "último equipo con el que jugaron"),
                ("Fecha en 2 fuentes", f'{(data["comprobacion_fecha"] == "2 fuentes").sum():,}'.replace(",", "."), "coinciden"),
                ("Fichas completas", f'{(data["ficha_completa"] == "sí").sum():,}'.replace(",", "."), "todo comprobado")])

    a, b, c, d = st.columns(4)
    search = a.text_input("Nombre o equipo", key="eu_search")
    leagues = b.multiselect("Liga", sorted(x for x in data["liga"].dropna().unique() if x), key="eu_league", placeholder="Todas")
    positions = c.multiselect("Posición", sorted(data["posicion"].dropna().unique()), format_func=position_label,
                              key="eu_position", placeholder="Todas")
    complete = d.selectbox("Comprobación", ["Todas las fichas", "Solo fichas completas"], key="eu_complete")
    e, f, g, _ = st.columns(4)
    youngest, oldest = int(data["edad"].min()) if data["edad"].notna().any() else 16, 45
    oldest = max(oldest, int(data["edad"].max()) if data["edad"].notna().any() else oldest)
    ages = e.slider("Edad", youngest, oldest, (youngest, oldest), key="eu_age")
    minutes = f.number_input("Minutos de liga mínimos", min_value=0, step=90, value=0, key="eu_minutes")
    order = g.selectbox("Ordenar por", list(ORDER), key="eu_order")

    keep = pd.Series(True, index=data.index)
    if search:
        text = data["nombre"].fillna("") + " " + data["equipo"].fillna("")
        keep &= text.str.casefold().str.contains(search.casefold(), regex=False)
    if leagues:
        keep &= data["liga"].isin(leagues)
    if positions:
        keep &= data["posicion"].isin(positions)
    if complete == "Solo fichas completas":
        keep &= data["ficha_completa"] == "sí"
    if ages != (youngest, oldest):  # a narrowed range leaves out players without a confirmed age
        keep &= data["edad"].between(*ages)
    if minutes:
        keep &= data["minutos_liga"].fillna(0) >= minutes
    column = ORDER[order]
    found = data[keep].sort_values(column, ascending=column == "nombre", kind="stable")

    st.caption(f"{len(found)} jugadores. Se muestran los primeros {min(len(found), SHOWN)}. Selecciona una fila para ver el detalle.")
    if found.empty:
        theme.note("Ningún jugador cumple todos los filtros.")
        return
    page = found.head(SHOWN)
    table = pd.DataFrame({
        "Jugador": page["nombre"], "Pos": page["posicion"], "Equipo": page["equipo"], "Liga": page["liga"],
        "Edad": page["edad"], "PJ": page["partidos_liga"], "Min": page["minutos_liga"], "G": page["goles_liga"],
        "A": page["asistencias_liga"], "Ficha completa": page["ficha_completa"],
    })
    event = st.dataframe(table, width="stretch", hide_index=True, height=460, on_select="rerun",
                         selection_mode="single-row", placeholder="—")
    selected = event.selection.rows
    if selected and selected[0] < len(page):
        _detail(page.iloc[selected[0]])
    else:
        _detail(page.iloc[0])
    csv_button("Exportar resultado (CSV)", found, "base_jugadores_europa.csv")
