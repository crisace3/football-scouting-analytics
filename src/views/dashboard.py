import streamlit as st

from src import db
from src.analytics import position_label, ranking
from src.ui import charts, theme
from src.views.common import open_profile, player_label


def render(records, pipeline_available):
    theme.header("Departamento de captación", "Centro de mando", "Estado de la red, prioridades y calidad de la información.")
    if not records:
        theme.note("Todavía no hay jugadores. Añade el primero en la sección Jugadores.")
        return
    priority = [r for r in records if r["priority"] == "priority_watch"]
    observed = [r for r in records if r["overall"]]
    theme.kpis([
        ("Jugadores en base", len(records), f'{len({r.get("competition") for r in records if r.get("competition")})} competiciones'),
        ("Prioridad alta", len(priority), "candidatos a visionado"),
        ("En seguimiento", sum(1 for r in records if r["stage"] and r["stage"] != "descartado"), "en el proceso de captación"),
        ("Observados", len(observed), "con evaluación propia"),
        ("Partidos", len(db.list_matches()), "registrados"),
    ])

    theme.section("Prioridades de visionado")
    top = ranking(priority, "index", limit=6) or ranking(records, "index", limit=6)
    if top:
        theme.cards(top)
        left, right = st.columns([3, 1])
        chosen = left.selectbox("Abrir ficha", top, format_func=player_label, key="dash_pick", label_visibility="collapsed")
        right.button("Abrir ficha", on_click=open_profile, args=(chosen["id"],), width="stretch", key="dash_open")
    else:
        theme.note("Aún no hay muestra estadística suficiente para ordenar prioridades.")

    left, right = st.columns(2, gap="large")
    with left:
        theme.section("Cobertura por competición")
        counts = {}
        for r in records:
            name = r.get("competition") or "Sin competición"
            counts[name] = counts.get(name, 0) + 1
        ordered = sorted(counts.items(), key=lambda x: -x[1])[:10]
        st.plotly_chart(charts.hbar([a for a, _ in ordered], [b for _, b in ordered]), width="stretch")
    with right:
        theme.section("Calidad de la información")
        total = len(records)
        checks = [
            ("Con estadísticas de liga", sum(1 for r in records if r.get("minutes") is not None)),
            ("Con fecha de nacimiento", sum(1 for r in records if r["audit"].get("date_of_birth"))),
            ("Muestra de 180 min o más", sum(1 for r in records if (r.get("minutes") or 0) >= 180)),
            ("Ficha verificada", sum(1 for r in records if r["audit_status"] == "verified")),
            ("Con observación propia", len(observed)),
        ]
        theme.bars([(label, f"{n}/{total}", 100 * n / total, f"{100 * n / total:.0f}%") for label, n in checks])

    theme.section("Líder de producción por posición")
    leaders = []
    for code in ("POR", "DFC", "LD", "LI", "MCD", "MC", "MP", "ED", "EI", "DC"):
        best = ranking(records, "index", position=code, limit=1)
        if best:
            leaders.append((position_label(code), best[0]["name"], best[0]["index"] * 10, f'{best[0]["index"]:.2f}'))
    theme.bars(leaders, wide=True)
    theme.note("El índice de producción compara estadísticas dentro de cada posición. No es una nota global ni una recomendación de fichaje.")
