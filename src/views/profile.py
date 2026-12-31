import pandas as pd
import streamlit as st

from src import db
from src.analytics import (AUDIT_LABELS, SCOPE_LABELS, CONFIDENCE_LABELS, METRICS, MIN_MINUTES, matrix_score, number,
                           percentiles, position_label, similar_players)
from src.pdf_report import build_dossier
from src.role_profiles import POSITIONS, get_role_profile, get_roles
from src.scoring import CATEGORY_FIELDS
from src.ui import charts, theme
from src.views.common import flash, open_profile, player_label
from src.views.database import POSITION_CODES


def criteria_rows(record, profile):
    saved = (record.get("report") or {}).get("criterion_scores") or {}
    rows = []
    for c in profile["criteria"]:
        item = saved.get(c["criterion"]) or {}
        rows.append({"criterion": c["criterion"], "weight": c["weight"], "description": c["description"],
                     "score": number(item.get("score")), "item": item})
    return rows


def _safe_url(url):
    return str(url or "").startswith(("http://", "https://"))


def _pipeline(record, available):
    theme.section("Proceso de captación")
    if not available:
        theme.note("El seguimiento necesita la tabla player_pipeline en Supabase (ver supabase/migrations).")
        return
    stages = list(db.PIPELINE_STAGES)
    with st.form(f'pipe_{record["id"]}'):
        a, b = st.columns([1, 2])
        stage = a.selectbox("Fase", stages, index=stages.index(record["stage"]) if record["stage"] in stages else 0,
                            format_func=db.PIPELINE_STAGES.get)
        text = b.text_input("Nota del analista", value=record["stage_note"])
        save = st.form_submit_button("Actualizar seguimiento" if record["stage"] else "Añadir a seguimiento")
    if save:
        db.set_pipeline(record["id"], stage, text)
        flash("Seguimiento actualizado.")
        st.rerun()
    if record["stage"] and st.button("Quitar del seguimiento", key=f'unpipe_{record["id"]}'):
        db.remove_pipeline(record["id"])
        flash("Jugador retirado del seguimiento.")
        st.rerun()


def _summary(record, records, pct, profile, rows):
    left, right = st.columns(2, gap="large")
    with left:
        theme.section("Producción frente a su posición")
        theme.bars([(METRICS[k], "—" if v is None else f'{v:.2f}' if k.endswith("90") else f'{v:.0f}', p, "—" if p is None else f"P{p}")
                    for k, (v, p, _) in pct.items()])
        if (record.get("minutes") or 0) < MIN_MINUTES:
            theme.note(f"Menos de {MIN_MINUTES} minutos de liga: no se calculan percentiles.")
        else:
            st.caption("Percentil entre jugadores de su posición con 180+ minutos. No ajustado por nivel de liga.")
    with right:
        theme.section("Perfil de rol")
        if rows:
            series = [("Estimación de escritorio", [r["score"] for r in rows])]
            observed = next((e for e in db.get_role_evaluations(record["id"])
                             if e.get("position") == record.get("position") and e.get("role") == profile["role"]), None)
            if observed:
                series.append(("Observación propia", [number((observed["scores"].get(r["criterion"]) or {}).get("score")) for r in rows]))
            st.plotly_chart(charts.radar([r["criterion"] for r in rows], series, 10), width="stretch")
            st.caption("La estimación de escritorio no es observación de vídeo." + (" La línea azul es tu evaluación." if observed else ""))
        else:
            theme.note("Sin matriz para esta posición.")

    report = record["report"]
    a, b = st.columns(2, gap="large")
    with a:
        theme.section("Fortalezas documentadas")
        theme.bullet_list(report.get("strengths"))
    with b:
        theme.section("A validar en vídeo")
        theme.bullet_list(report.get("development_priorities"))

    theme.section("Perfiles afines")
    alike = similar_players(records, record)
    if not alike:
        theme.note("No hay datos suficientes para buscar perfiles afines.")
    for score, other in alike:
        x, y = st.columns([5, 1])
        with x:
            theme.bars([(other["name"], f'{other.get("age") or "—"} años', score, f"{score}%")], wide=True)
        y.button("Ver ficha", key=f'alike_{other["id"]}', on_click=open_profile, args=(other["id"],), width="stretch")
    if alike:
        st.caption("Afinidad calculada con producción por percentiles y edad. Orienta la búsqueda; no sustituye al visionado.")


def _role_tab(record):
    position = record.get("position")
    if position not in POSITIONS:
        theme.note("Asigna una posición para ver la matriz de rol.")
        return
    roles = get_roles(position)
    role = st.selectbox("Rol específico", roles, index=roles.index(record["role"]) if record["role"] in roles else 0, key=f'role_{record["id"]}')
    profile = get_role_profile(position, role)
    theme.note(profile["description"])
    rows = criteria_rows(record, profile)
    theme.section("Estimación documental por criterio")
    theme.bars([(r["criterion"], f'{r["weight"]}%', None if r["score"] is None else r["score"] * 10,
                 "—" if r["score"] is None else f'{r["score"]:.1f}') for r in rows])
    scored = {r["criterion"]: {"score": r["score"], "weight": r["weight"]} for r in rows}
    total = matrix_score(scored)
    if total is not None:
        cover = sum(r["weight"] for r in rows if r["score"] is not None)
        st.caption(f"Media ponderada estimada: {total:.2f}/10 · cobertura del {cover}% de la matriz.")
    elif role != record["role"]:
        st.caption(f'Las estimaciones guardadas corresponden al rol «{record["role"]}».')
    with st.expander("Qué observar y cómo se ha estimado"):
        for r in rows:
            item = r["item"]
            st.markdown(f'**{r["criterion"]}** — {r["description"]}')
            if item.get("explanation"):
                st.caption(f'{item["explanation"]} Confianza: {item.get("confidence", "low")} · muestra {item.get("sample") or "—"}.')
            if _safe_url(item.get("source_url")):
                st.markdown(f'[Fuente: {item.get("provider") or "consultar"}]({item["source_url"]})')

    theme.section("Evaluación observacional por rol")
    st.caption("Solo tras ver partidos o vídeo. El 5 inicial es el valor del formulario, no una nota del jugador.")
    with st.form(f'role_form_{record["id"]}_{role}'):
        scores, cols = {}, st.columns(2)
        for i, c in enumerate(profile["criteria"]):
            with cols[i % 2]:
                scores[c["criterion"]] = {"score": st.slider(c["criterion"], 1, 10, 5, key=f'rs_{record["id"]}_{role}_{i}', help=c["description"]),
                                          "weight": c["weight"]}
        analyst = st.text_input("Analista responsable")
        context = st.text_input("Contexto (partido, rival, competición o periodo)")
        comments = st.text_area("Observaciones cualitativas")
        save = st.form_submit_button("Guardar evaluación por rol")
    if save:
        weighted = db.add_role_evaluation(record["id"], position, role, scores, analyst.strip(), context.strip(), comments.strip())
        flash(f"Evaluación por rol guardada. Nota ponderada: {weighted:.2f}/10")
        st.rerun()


def _evaluation_tab(record, history):
    theme.section("Evaluación técnica observacional")
    latest = history[0] if history else {}
    with st.form(f'evaluation_{record["id"]}'):
        scores, cols = {}, st.columns(2)
        for i, (field, label) in enumerate(CATEGORY_FIELDS.items()):
            default = int(round(number(latest.get(field)) or 5))
            with cols[i % 2]:
                scores[field] = st.slider(label, 1, 10, max(1, min(10, default)), key=f'ev_{record["id"]}_{field}')
        analyst = st.text_input("Analista responsable", value=latest.get("evaluator") or "", key=f'ev_a_{record["id"]}')
        context = st.text_input("Contexto (partido, rival, fecha y competición)", key=f'ev_c_{record["id"]}')
        comments = st.text_area("Observaciones cualitativas", key=f'ev_t_{record["id"]}')
        st.caption("Sin evaluación previa, el 5 es solo el valor inicial del formulario.")
        save = st.form_submit_button("Guardar evaluación técnica")
    if save:
        db.add_evaluation(record["id"], scores, analyst.strip(), context.strip(), comments.strip())
        flash("Evaluación observacional guardada.")
        st.rerun()
    theme.section("Historial")
    roles = db.get_role_evaluations(record["id"])
    if history:
        st.dataframe(pd.DataFrame([{"Fecha": str(x.get("created_at") or "")[:10], "Analista": x.get("evaluator"), "Contexto": x.get("context"),
                                    **{label: x.get(f) for f, label in CATEGORY_FIELDS.items()}, "Global": x.get("overall"),
                                    "Observaciones": x.get("comments")} for x in history]), width="stretch", hide_index=True)
    if roles:
        st.dataframe(pd.DataFrame([{"Fecha": str(x.get("created_at") or "")[:10], "Rol": x.get("role"), "Nota ponderada": x.get("overall"),
                                    "Analista": x.get("evaluator"), "Contexto": x.get("context"), "Observaciones": x.get("comments")}
                                   for x in roles]), width="stretch", hide_index=True)
    if not history and not roles:
        theme.note("Todavía no hay evaluaciones observacionales de este jugador.")


def _data_tab(record):
    report, audit = record["report"], record["audit"]
    theme.section("Estadísticas por competición")
    if record["lines"]:
        st.dataframe(pd.DataFrame([{"Temporada": x.get("season"), "Competición": x.get("competition"), "Equipo": x.get("team"),
                                    "Ámbito": SCOPE_LABELS.get(x.get("sample_scope"), x.get("sample_scope")), "PJ": x.get("appearances"), "Titular": x.get("starts"),
                                    "Min": x.get("minutes"), "Goles": x.get("goals"), "Asist.": x.get("assists"),
                                    "Paradas": x.get("saves"), "Porterías a cero": x.get("clean_sheets"),
                                    "Proveedor": x.get("provider"), "Fuente": x.get("source_url")} for x in record["lines"]]),
                     width="stretch", hide_index=True, placeholder="—", column_config={"Fuente": st.column_config.LinkColumn("Fuente", display_text="Consultar")})
    else:
        theme.note("No hay líneas estadísticas importadas.")
    for title, key in (("Resumen técnico", "technical_summary"), ("Perfil táctico", "tactical_summary"),
                       ("Perfil físico", "physical_summary"), ("Toma de decisiones", "decision_summary"),
                       ("Evidencia", "evidence_summary")):
        if report.get(key):
            theme.section(title)
            st.write(report[key])
    theme.section("Auditoría de la ficha")
    theme.kpis([("Estado", AUDIT_LABELS.get(record["audit_status"], "Pendiente"), ""),
                ("Confianza", CONFIDENCE_LABELS.get(audit.get("confidence"), "Baja"), ""),
                ("Nacimiento", audit.get("date_of_birth") or "—", "sin verificar" if not audit.get("date_of_birth") else ""),
                ("Cobertura", f'{record["coverage"]:.0f}%', "de fuentes")])
    theme.section("Limitaciones")
    theme.bullet_list(report.get("data_limitations"))
    theme.section("Fuentes")
    for url in report.get("source_urls") or []:
        if _safe_url(url):
            st.markdown(f"- [{url}]({url})")
    if record.get("notes"):
        theme.section("Notas de la ficha")
        st.write(record["notes"])


def _edit_tab(record):
    pid = record["id"]
    with st.form(f"edit_player_{pid}"):
        x, y, z = st.columns(3)
        name = x.text_input("Nombre", value=record["name"])
        team = y.text_input("Equipo", value=record.get("team") or "")
        position = z.selectbox("Posición", POSITION_CODES, index=POSITION_CODES.index(record["position"]) if record.get("position") in POSITION_CODES else 10,
                               format_func=position_label)
        d, e, f = st.columns(3)
        age = d.number_input("Edad", min_value=18, max_value=25, value=max(18, min(25, int(record.get("age") or 20))))
        feet = ["Derecha", "Izquierda", "Ambas", "Desconocida", ""]
        foot = e.selectbox("Pierna dominante", feet, index=feet.index(record.get("foot") or "") if (record.get("foot") or "") in feet else 4)
        competition = f.text_input("Competición", value=record.get("competition") or "")
        notes = st.text_area("Notas", value=record.get("notes") or "")
        save = st.form_submit_button("Actualizar ficha")
    if save:
        try:
            db.update_player(pid, name, team, position, int(age), notes, foot, competition)
            flash("Ficha actualizada.")
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    theme.section("Zona de riesgo")
    confirm = st.checkbox(f'Confirmo que quiero eliminar a {record["name"]} y todos sus datos asociados (no se puede deshacer)', key=f"confirm_delete_{pid}")
    if st.button("Eliminar jugador", disabled=not confirm, key=f"delete_{pid}"):
        db.delete_player(pid)
        st.session_state.pop("player_id", None)
        flash("Jugador eliminado.")
        st.rerun()


def _remember_pick():
    st.session_state["player_id"] = st.session_state["profile_pick"]


def render(records, pipeline_available):
    theme.header("Expediente individual", "Ficha de jugador", "Producción, rol, observación propia y trazabilidad.")
    if not records:
        theme.note("Primero registra un jugador en la sección Jugadores.")
        return
    ids = [r["id"] for r in records]
    by_id = {r["id"]: r for r in records}
    current = st.session_state.get("player_id")
    if current not in by_id:
        current = max(records, key=lambda r: r["index"] or 0)["id"]
    # The widget key mirrors "player_id", which survives page changes and can be set by other screens.
    st.session_state["player_id"] = current
    st.session_state["profile_pick"] = current
    picked = st.selectbox("Jugador", ids, key="profile_pick", format_func=lambda i: player_label(by_id[i]),
                          on_change=_remember_pick)
    record = by_id[picked]
    pct = percentiles(records, record)
    position = record.get("position")
    profile, rows = None, []
    if position in POSITIONS:
        roles = get_roles(position)
        profile = get_role_profile(position, record["role"] if record["role"] in roles else roles[0])
        rows = criteria_rows(record, profile)
    history = db.get_evaluations(picked)

    theme.profile_header(record)
    theme.kpis([("Índice de producción", theme.fmt(record["index"], 2), "sobre 10, dentro de su posición"),
                ("Matriz de rol", theme.fmt(record["matrix"], 2), "estimación de escritorio"),
                ("Observación propia", theme.fmt(record["overall"], 2), f'{len(history)} {"evaluación técnica" if len(history) == 1 else "evaluaciones técnicas"}'),
                ("Minutos de liga", theme.fmt(record.get("minutes")), record.get("stat_competition") or "sin muestra"),
                ("Partidos", theme.fmt(record.get("appearances")), f'{theme.fmt(record.get("goals"))} goles · {theme.fmt(record.get("assists"))} asist.')])
    observation = history[0] if history else None
    st.download_button("Descargar informe PDF", data=build_dossier(record, pct, rows, observation),
                       file_name=f'informe_{record["id"]}.pdf', mime="application/pdf", key=f"pdf_{picked}")

    summary, role, evaluation, data, edit = st.tabs(["Resumen", "Rol", "Evaluación", "Datos y fuentes", "Editar"])
    with summary:
        _summary(record, records, pct, profile, rows)
        _pipeline(record, pipeline_available)
    with role:
        _role_tab(record)
    with evaluation:
        _evaluation_tab(record, history)
    with data:
        _data_tab(record)
    with edit:
        _edit_tab(record)
