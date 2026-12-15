import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
import plotly.express as px
import streamlit as st

from src.db import (
    init_db, list_players, add_player, update_player, delete_player,
    list_matches, add_match, add_evaluation, get_evaluations,
    add_role_evaluation, get_role_evaluations,
    get_player_audit, get_player_season_stats, list_player_audits, list_all_player_season_stats, upsert_player_audit,
    import_players_csv, import_scouting_evaluations_json, import_player_audit_stats_json, export_players_csv, export_evaluations_csv, export_matches_csv,
    export_role_evaluations_csv, export_player_audits_csv, export_player_season_stats_csv, export_players_import_template, is_supabase_configured, get_storage_backend
)
from src.scoring import calculate_overall, CATEGORY_FIELDS
from src.auth import verify_app_password

st.set_page_config(page_title="Football Scouting Analytics", page_icon="⚽", layout="wide")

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
    st.title("⚽ Football Scouting Analytics")
    with st.form("scouting_login"):
        candidate = st.text_input("Contraseña de acceso", type="password")
        login = st.form_submit_button("Acceder", type="primary")
        if login:
            if verify_app_password(candidate, expected_password):
                st.session_state["scouting_authenticated"] = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
    st.stop()

with st.sidebar:
    if st.button("Cerrar sesión"):
        st.session_state["scouting_authenticated"] = False
        st.rerun()

init_db()
st.title("⚽ Football Scouting & Performance Analytics")
if is_supabase_configured():
    st.success("Almacenamiento conectado: Supabase PostgreSQL.")
else:
    st.warning(
        "Almacenamiento actual: SQLite local. Para persistencia fiable en Streamlit Cloud, "
        "configura Supabase siguiendo los pasos de README.md. No uses esta instancia como "
        "única copia de datos profesionales."
    )
st.caption("Plataforma de trabajo para scouting, evaluación y análisis futbolístico.")

players = list_players()
page = st.sidebar.radio(
    "Navegación",
    ["Dashboard", "Jugadores", "Evaluación técnica", "Matriz por posición", "Comparador", "Auditoría y estadísticas", "Partidos y observaciones", "Importar / exportar"]
)

if page == "Dashboard":
    st.subheader("Resumen de scouting")
    audit_snapshot = list_player_audits()
    stat_snapshot = list_all_player_season_stats()
    evaluated = [p for p in players if float(p.get("overall") or 0) > 0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jugadores", len(players))
    c2.metric("Evaluados", len(evaluated))
    c3.metric("Partidos", len(list_matches()))
    c4.metric("Fichas verificadas", sum(1 for a in audit_snapshot if a.get("verification_status") == "verified"))
    st.caption(
        f"Auditoría: {sum(1 for a in audit_snapshot if a.get('verification_status') == 'pending')} pendientes · "
        f"{sum(1 for a in audit_snapshot if a.get('verification_status') == 'partial')} parciales · "
        f"{sum(1 for a in audit_snapshot if a.get('verification_status') == 'conflict')} en conflicto. "
        f"Estadísticas con fuente: {len(stat_snapshot)} líneas."
    )
    if evaluated:
        avg = round(sum(float(p["overall"]) for p in evaluated) / len(evaluated), 1)
        st.metric("Media de valoración (solo jugadores evaluados)", f"{avg:.1f}/10")
    else:
        st.info("Aún no hay evaluaciones deportivas. La media no se calcula hasta disponer de observaciones.")
    if players:
        df = pd.DataFrame(players)
        st.subheader("Jugadores por posición")
        pos = df["position"].fillna("Sin posición").value_counts().rename_axis("Posición").reset_index(name="Jugadores")
        st.plotly_chart(px.bar(pos, x="Posición", y="Jugadores"), use_container_width=True)
        st.subheader("Mejores valoraciones globales")
        if evaluated:
            top = pd.DataFrame(evaluated).sort_values("overall", ascending=False).head(10)
            st.dataframe(top[["name", "team", "position", "age", "overall"]], use_container_width=True, hide_index=True)
        else:
            st.caption("El ranking aparecerá cuando existan evaluaciones reales.")
    else:
        st.info("Todavía no hay jugadores. Añade el primero desde la sección Jugadores.")

elif page == "Jugadores":
    st.subheader("Base de datos de jugadores")
    with st.expander("Añadir jugador", expanded=not players):
        with st.form("new_player"):
            a, b, c = st.columns(3)
            name = a.text_input("Nombre *")
            team = b.text_input("Equipo")
            position = c.selectbox("Posición", ["POR", "DFC", "LD", "LI", "MC", "MCD", "MP", "ED", "EI", "DC", "Otro"])
            d, e, f = st.columns(3)
            age = d.number_input("Edad", min_value=18, max_value=25, value=20)
            foot = e.selectbox("Pierna dominante", ["Derecha", "Izquierda", "Ambas", "Desconocida"])
            competition = f.text_input("Competición")
            notes = st.text_area("Notas")
            submitted = st.form_submit_button("Guardar jugador", type="primary")
            if submitted:
                if not name.strip():
                    st.error("El nombre es obligatorio.")
                else:
                    try:
                        add_player(name.strip(), team.strip(), position, int(age), foot, competition.strip(), notes.strip())
                        st.success("Jugador guardado.")
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))

    if players:
        df = pd.DataFrame(players)
        filter_cols = st.columns([2, 1, 2, 1, 1, 1])
        search = filter_cols[0].text_input("Buscar por nombre o equipo")
        position_filter = filter_cols[1].selectbox("Posición", ["Todas"] + sorted(df["position"].dropna().unique().tolist()))
        competition_filter = filter_cols[2].selectbox("Competición", ["Todas"] + sorted(df["competition"].fillna("").replace("", "Sin competición").unique().tolist()))
        age_filter = filter_cols[3].selectbox("Edad", ["Todas", "18–20", "21–23", "24–25"])
        evaluation_filter = filter_cols[4].selectbox("Evaluación", ["Todas", "Evaluados", "Sin evaluar"])
        scope_filter = filter_cols[5].selectbox("Ámbito", ["Todas", "Ligas objetivo", "Top 5", "Fuera de Europa"])
        if search:
            mask = df.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
            df = df[mask]
        if position_filter != "Todas":
            df = df[df["position"] == position_filter]
        if competition_filter != "Todas":
            selected_competition = "" if competition_filter == "Sin competición" else competition_filter
            df = df[df["competition"].fillna("") == selected_competition]
        if age_filter == "18–20":
            df = df[df["age"].between(18, 20)]
        elif age_filter == "21–23":
            df = df[df["age"].between(21, 23)]
        elif age_filter == "24–25":
            df = df[df["age"].between(24, 25)]
        if evaluation_filter == "Evaluados":
            df = df[df["overall"].fillna(0).astype(float) > 0]
        elif evaluation_filter == "Sin evaluar":
            df = df[df["overall"].fillna(0).astype(float) <= 0]
        top_five = {
            "Premier League (Inglaterra)", "Bundesliga (Alemania)", "Ligue 1 (Francia)",
            "Serie A (Italia)", "LaLiga (España)", "Primera División (España)"
        }
        outside_europe = {"Saudi Pro League (Arabia Saudí)"}
        if scope_filter == "Ligas objetivo":
            df = df[~df["competition"].isin(top_five | outside_europe)]
        elif scope_filter == "Top 5":
            df = df[df["competition"].isin(top_five)]
        elif scope_filter == "Fuera de Europa":
            df = df[df["competition"].isin(outside_europe)]
        st.caption(f"{len(df)} jugadores coinciden con los filtros.")
        st.dataframe(df[["id", "name", "team", "position", "age", "foot", "competition", "overall"]], use_container_width=True, hide_index=True)
        st.markdown("#### Editar o eliminar")
        options = {f'{p["name"]} · {p["team"] or "Sin equipo"} (#{p["id"]})': p for p in players}
        selected_label = st.selectbox("Selecciona un jugador", list(options))
        selected = options[selected_label]
        with st.form("edit_player"):
            x, y, z = st.columns(3)
            new_name = x.text_input("Nombre", value=selected["name"])
            new_team = y.text_input("Equipo", value=selected["team"] or "")
            positions = ["POR", "DFC", "LD", "LI", "MC", "MCD", "MP", "ED", "EI", "DC", "Otro"]
            new_pos = z.selectbox("Posición", positions, index=positions.index(selected["position"]) if selected["position"] in positions else 10)
            d, e, f = st.columns(3)
            new_age = d.number_input("Edad", min_value=18, max_value=25, value=int(selected["age"] or 20))
            feet = ["Derecha", "Izquierda", "Ambas", "Desconocida", ""]
            current_foot = selected.get("foot") or ""
            new_foot = e.selectbox("Pierna dominante", feet, index=feet.index(current_foot) if current_foot in feet else 4)
            new_competition = f.text_input("Competición", value=selected.get("competition") or "")
            new_notes = st.text_area("Notas", value=selected["notes"] or "")
            save = st.form_submit_button("Actualizar ficha")
            if save:
                try:
                    update_player(
                        selected["id"], new_name, new_team, new_pos, int(new_age),
                        new_notes, new_foot, new_competition
                    )
                    st.success("Ficha actualizada.")
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        if st.button("Eliminar jugador seleccionado", type="secondary"):
            delete_player(selected["id"])
            st.warning("Jugador eliminado.")
            st.rerun()
    else:
        st.info("No hay jugadores registrados todavía.")

elif page == "Evaluación técnica":
    st.subheader("Evaluación individual")
    if not players:
        st.info("Primero registra un jugador.")
    else:
        chosen = st.selectbox("Jugador", players, format_func=lambda p: f'{p["name"]} — {p["team"] or "Sin equipo"}')
        st.caption("Puntúa cada dimensión de 1 a 10. Utiliza el mismo criterio de observación para mantener consistencia.")
        with st.form("evaluation"):
            scores = {}
            cols = st.columns(2)
            for i, (field, label) in enumerate(CATEGORY_FIELDS.items()):
                with cols[i % 2]:
                    scores[field] = st.slider(label, 1, 10, 5)
            evaluator = st.text_input("Analista")
            context = st.text_input("Contexto (rival, fecha, competición)")
            comments = st.text_area("Observaciones cualitativas")
            save_eval = st.form_submit_button("Guardar evaluación", type="primary")
            if save_eval:
                add_evaluation(chosen["id"], scores, evaluator, context, comments)
                st.success("Evaluación guardada.")
                st.rerun()
        history = get_evaluations(chosen["id"])
        if history:
            st.markdown("#### Historial de evaluaciones")
            hist = pd.DataFrame(history)
            st.dataframe(hist, use_container_width=True, hide_index=True)
            latest = history[0]
            vals = {k: latest[k] for k in CATEGORY_FIELDS}
            st.metric("Valoración global de la última evaluación", f'{calculate_overall(vals):.1f}/10')


elif page == "Matriz por posición":
    from src.role_profiles import POSITIONS, get_roles, get_role_profile

    st.subheader("Matriz de scouting por posición y rol")
    st.caption(
        "Biblioteca de criterios para orientar la observación. Los pesos indican la importancia "
        "relativa de cada indicador dentro del rol, no una nota automática del futbolista."
    )
    left, right = st.columns(2)
    position = left.selectbox("Posición", list(POSITIONS), format_func=lambda p: POSITIONS[p]["label"])
    role_names = get_roles(position)
    role = right.selectbox("Rol específico", role_names)
    profile = get_role_profile(position, role)

    st.markdown(f"### {profile['name']}")
    st.write(profile["description"])
    matrix = pd.DataFrame(profile["criteria"])
    matrix["Peso"] = matrix["weight"].map(lambda value: f"{value}%")
    matrix = matrix.rename(columns={"criterion": "Indicador", "description": "Qué observar"})
    st.dataframe(matrix[["Indicador", "Qué observar", "Peso"]], use_container_width=True, hide_index=True)
    st.divider()
    st.subheader("Evaluar jugador con esta matriz")
    if not players:
        st.info("Primero registra un jugador en la sección Jugadores.")
    else:
        eligible = [p for p in players if p.get("position") == position]
        if not eligible:
            st.warning("No hay jugadores registrados con esta posición. Añade o actualiza un jugador para continuar.")
        else:
            chosen_player = st.selectbox(
                "Jugador a evaluar", eligible,
                format_func=lambda p: f'{p["name"]} · {p.get("team") or "Sin equipo"}'
            )
            st.caption("Valora cada indicador de 1 a 10. La nota final se calcula automáticamente según los pesos de la matriz.")
            with st.form("role_evaluation_form"):
                role_scores = {}
                for idx, criterion in enumerate(profile["criteria"]):
                    st.markdown(f'**{criterion["criterion"]}** · {criterion["weight"]}%')
                    st.caption(criterion["description"])
                    role_scores[criterion["criterion"]] = {
                        "score": st.slider(
                            f'Nota · {criterion["criterion"]}', 1, 10, 5,
                            key=f'role_score_{position}_{role}_{idx}'
                        ),
                        "weight": criterion["weight"],
                    }
                role_evaluator = st.text_input("Analista responsable")
                role_context = st.text_input("Contexto (partido, rival, competición o periodo)")
                role_comments = st.text_area("Observaciones cualitativas")
                save_role = st.form_submit_button("Guardar evaluación por rol", type="primary")
                if save_role:
                    weighted = add_role_evaluation(
                        chosen_player["id"], position, role, role_scores,
                        role_evaluator.strip(), role_context.strip(), role_comments.strip()
                    )
                    st.success(f"Evaluación guardada. Nota ponderada: {weighted:.2f}/10")
                    st.rerun()

            role_history = get_role_evaluations(chosen_player["id"])
            filtered_history = [item for item in role_history if item["position"] == position and item["role"] == role]
            if filtered_history:
                st.markdown("#### Historial de este jugador y rol")
                history_rows = [{
                    "Fecha": item.get("created_at", ""),
                    "Jugador": chosen_player["name"],
                    "Posición": item["position"],
                    "Rol": item["role"],
                    "Nota ponderada": item["overall"],
                    "Analista": item.get("evaluator", ""),
                    "Contexto": item.get("context", ""),
                } for item in filtered_history]
                st.dataframe(pd.DataFrame(history_rows), use_container_width=True, hide_index=True)
                latest = filtered_history[0]
                st.markdown("#### Desglose de la última evaluación")
                breakdown = pd.DataFrame([
                    {"Indicador": name, "Nota": values["score"], "Peso": f'{values["weight"]}%'}
                    for name, values in latest["scores"].items()
                ])
                st.dataframe(breakdown, use_container_width=True, hide_index=True)

elif page == "Comparador":
    st.subheader("Comparación de futbolistas")
    if len(players) < 2:
        st.info("Registra al menos dos jugadores para compararlos.")
    else:
        labels = {f'{p["name"]} — {p["position"]} ({p["team"] or "Sin equipo"})': p for p in players}
        chosen_labels = st.multiselect("Selecciona entre 2 y 5 jugadores", list(labels), default=list(labels)[:2], max_selections=5)
        if len(chosen_labels) >= 2:
            selected_players = [labels[x] for x in chosen_labels]
            rows = []
            for p in selected_players:
                evs = get_evaluations(p["id"])
                row = {"Jugador": p["name"], "Equipo": p["team"], "Posición": p["position"]}
                if evs:
                    for field, label in CATEGORY_FIELDS.items():
                        row[label] = evs[0][field]
                else:
                    for label in CATEGORY_FIELDS.values():
                        row[label] = None
                rows.append(row)
            comp = pd.DataFrame(rows)
            st.dataframe(comp, use_container_width=True, hide_index=True)
            numeric = list(CATEGORY_FIELDS.values())
            if comp[numeric].notna().any().any():
                long = comp.melt(id_vars=["Jugador"], value_vars=numeric, var_name="Dimensión", value_name="Valor")
                st.plotly_chart(px.line_polar(long, r="Valor", theta="Dimensión", color="Jugador", line_close=True, range_r=[0, 10]), use_container_width=True)
            else:
                st.info("Guarda al menos una evaluación por jugador para ver el gráfico comparativo.")

elif page == "Auditoría y estadísticas":
    st.subheader("Control de calidad, trazabilidad y rendimiento")
    st.caption("La ficha solo se considera verificada cuando identidad, fecha de nacimiento, equipo, posición y pie tienen fuentes registradas. Las estadísticas se mantienen separadas por temporada y competición.")

    audit_rows = []
    stats_rows = []
    audit_by_player = {row["player_id"]: row for row in list_player_audits()}
    stats_by_player = {}
    for stat in list_all_player_season_stats():
        stats_by_player.setdefault(stat["player_id"], []).append(stat)
    for player in players:
        audit = audit_by_player.get(player["id"])
        stat_lines = stats_by_player.get(player["id"], [])
        audit_rows.append({
            "Jugador": player["name"],
            "Equipo": player.get("team", ""),
            "Posición": player.get("position", ""),
            "Estado": (audit or {}).get("verification_status", "pending"),
            "Confianza": (audit or {}).get("confidence", "low"),
            "Fecha nacimiento": (audit or {}).get("date_of_birth", ""),
            "Edad corte": (audit or {}).get("age_at_cutoff", ""),
            "Pie verificado": (audit or {}).get("preferred_foot", ""),
            "Estadísticas": len(stat_lines),
            "Discrepancias": len((audit or {}).get("discrepancies") or []),
        })
        for line in stat_lines:
            stats_rows.append({
                "Jugador": player["name"],
                "Temporada": line.get("season", ""),
                "Competición": line.get("competition", ""),
                "Equipo": line.get("team", ""),
                "PJ": line.get("appearances"),
                "Titularidades": line.get("starts"),
                "Minutos": line.get("minutes"),
                "Goles": line.get("goals"),
                "Asistencias": line.get("assists"),
                "Proveedor": line.get("provider", ""),
                "Fuente": line.get("source_url", ""),
                "Ámbito": line.get("sample_scope", ""),
            })

    audit_df = pd.DataFrame(audit_rows)
    if not audit_df.empty:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Jugadores", len(audit_df))
        c2.metric("Verificados", int((audit_df["Estado"] == "verified").sum()))
        c3.metric("Parciales / conflicto", int(audit_df["Estado"].isin(["partial", "conflict"]).sum()))
        c4.metric("Pendientes", int((audit_df["Estado"] == "pending").sum()))
        status_filter = st.multiselect(
            "Filtrar estado de auditoría",
            ["verified", "partial", "conflict", "pending"],
            default=["verified", "partial", "conflict", "pending"],
        )
        st.dataframe(
            audit_df[audit_df["Estado"].isin(status_filter)],
            use_container_width=True, hide_index=True
        )
        st.download_button(
            "Exportar estado de auditoría (CSV)",
            data=audit_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="auditoria_jugadores.csv", mime="text/csv"
        )
    else:
        st.info("Todavía no hay jugadores registrados.")

    st.markdown("#### Estadísticas contrastadas por temporada y competición")
    if stats_rows:
        stats_df = pd.DataFrame(stats_rows)
        st.dataframe(
            stats_df.drop(columns=["Fuente"]),
            use_container_width=True, hide_index=True
        )
        for row in stats_rows:
            st.markdown(
                f'- **{row["Jugador"]} · {row["Competición"]} {row["Temporada"]}:** '
                f'[Fuente]({row["Fuente"]}) · {row["Proveedor"]}'
            )
        st.download_button(
            "Exportar estadísticas (CSV)",
            data=stats_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="estadisticas_por_competicion.csv", mime="text/csv"
        )
    else:
        st.info("No hay líneas estadísticas importadas todavía. No se muestran valores estimados ni datos sin fuente.")

    st.markdown("#### Ficha de auditoría individual")
    if players:
        chosen_audit_player = st.selectbox(
            "Jugador", players, key="audit_player_selector",
            format_func=lambda p: f'{p["name"]} · {p.get("team") or "Sin equipo"}'
        )
        audit = audit_by_player.get(chosen_audit_player["id"])
        if audit:
            st.json(audit)
        else:
            st.warning("Este jugador aún no tiene ficha de auditoría.")
        audit = audit or {}
        with st.form("edit_player_audit"):
            st.caption("Registra solo datos respaldados por fuentes. Para marcar una ficha como verificada se exigen DOB, equipo, posición, pie y URL individual para cada campo.")
            x1, x2, x3 = st.columns(3)
            dob = x1.text_input("Fecha de nacimiento (AAAA-MM-DD)", value=str(audit.get("date_of_birth") or ""))
            age_cutoff = x2.text_input("Edad a fecha de corte", value=str(audit.get("age_at_cutoff") or ""))
            cutoff = x3.text_input("Fecha de corte", value=str(audit.get("cutoff_date") or "2026-12-15"))
            x4, x5, x6 = st.columns(3)
            playing_team = x4.text_input("Equipo actual", value=audit.get("playing_team") or chosen_audit_player.get("team") or "")
            owning_club = x5.text_input("Club propietario", value=audit.get("owning_club") or "")
            verified_position = x6.text_input("Posición verificada", value=audit.get("verified_position") or "")
            x7, x8 = st.columns(2)
            preferred_foot = x7.selectbox(
                "Pie verificado", ["", "Derecha", "Izquierda", "Ambas", "Desconocido"],
                index=["", "Derecha", "Izquierda", "Ambas", "Desconocido"].index(audit.get("preferred_foot") or "")
                if (audit.get("preferred_foot") or "") in ["", "Derecha", "Izquierda", "Ambas", "Desconocido"] else 0
            )
            is_loan = x8.checkbox("Cesión activa", value=bool(audit.get("is_loan")))
            st.markdown("**Fuentes por campo**")
            s1, s2 = st.columns(2)
            identity_url = s1.text_input("Fuente identidad / nacimiento", value=audit.get("identity_source_url") or "")
            club_url = s2.text_input("Fuente equipo / contrato", value=audit.get("club_source_url") or "")
            s3, s4 = st.columns(2)
            position_url = s3.text_input("Fuente posición", value=audit.get("position_source_url") or "")
            foot_url = s4.text_input("Fuente pie dominante", value=audit.get("foot_source_url") or "")
            s5, s6 = st.columns(2)
            status_options = ["pending", "partial", "verified", "conflict"]
            confidence_options = ["low", "medium", "high"]
            status = s5.selectbox("Estado", status_options, index=status_options.index(audit.get("verification_status") or "pending"))
            confidence = s6.selectbox("Confianza", confidence_options, index=confidence_options.index(audit.get("confidence") or "low"))
            discrepancies_text = st.text_area(
                "Discrepancias (una por línea)",
                value="\n".join(str(x) for x in (audit.get("discrepancies") or []))
            )
            audit_notes = st.text_area("Notas de auditoría", value=audit.get("notes") or "")
            save_audit = st.form_submit_button("Guardar auditoría", type="primary")
            if save_audit:
                try:
                    parsed_age = int(age_cutoff) if age_cutoff.strip() else None
                    upsert_player_audit(chosen_audit_player["id"], {
                        "date_of_birth": dob.strip() or None,
                        "age_at_cutoff": parsed_age,
                        "cutoff_date": cutoff.strip() or "2026-12-15",
                        "playing_team": playing_team.strip(),
                        "owning_club": owning_club.strip(),
                        "verified_position": verified_position.strip(),
                        "preferred_foot": preferred_foot,
                        "is_loan": is_loan,
                        "identity_source_url": identity_url.strip(),
                        "club_source_url": club_url.strip(),
                        "position_source_url": position_url.strip(),
                        "foot_source_url": foot_url.strip(),
                        "verification_status": status,
                        "confidence": confidence,
                        "discrepancies": [line.strip() for line in discrepancies_text.splitlines() if line.strip()],
                        "notes": audit_notes.strip(),
                    })
                    st.success("Auditoría guardada.")
                    st.rerun()
                except Exception as exc:
                    st.error(f"No se pudo guardar la auditoría: {exc}")
        selected_stats = stats_by_player.get(chosen_audit_player["id"], [])
        if selected_stats:
            st.dataframe(pd.DataFrame(selected_stats), use_container_width=True, hide_index=True)

elif page == "Partidos y observaciones":
    st.subheader("Seguimiento de partidos")
    with st.form("new_match"):
        a, b, c = st.columns(3)
        date = a.date_input("Fecha")
        opponent = b.text_input("Rival *")
        competition = c.text_input("Competición")
        d, e = st.columns(2)
        own_team = d.text_input("Equipo observado")
        result = e.text_input("Resultado (ej. 2-1)")
        phase = st.selectbox("Fase / contexto", ["Ataque", "Defensa", "Transición ofensiva", "Transición defensiva", "ABP", "General"])
        notes = st.text_area("Observaciones tácticas")
        save_match = st.form_submit_button("Guardar partido", type="primary")
        if save_match:
            if not opponent.strip():
                st.error("El rival es obligatorio.")
            else:
                add_match(str(date), opponent.strip(), competition.strip(), own_team.strip(), result.strip(), phase, notes.strip())
                st.success("Partido guardado.")
                st.rerun()
    matches = list_matches()
    if matches:
        st.markdown("#### Historial")
        st.dataframe(pd.DataFrame(matches), use_container_width=True, hide_index=True)
    else:
        st.info("Todavía no hay partidos registrados.")

elif page == "Importar / exportar":
    st.subheader("Importación y exportación")
    st.markdown("Sube un CSV con las columnas: `name, team, position, age, foot, competition, notes`.")
    st.info("Admite lotes de 1 a 500 jugadores con las 7 columnas indicadas. Valida edades de 18–25, posiciones y nombres; omite duplicados por nombre normalizado.")
    uploaded = st.file_uploader("Subir CSV de jugadores", type=["csv"])
    if uploaded is not None:
        try:
            preview = pd.read_csv(uploaded, encoding="utf-8-sig")
            uploaded.seek(0)
            st.caption(f"Vista previa: {len(preview)} filas · {len(preview.columns)} columnas")
            st.dataframe(preview.head(10), use_container_width=True, hide_index=True)
            if st.button("Importar jugadores", type="primary"):
                result = import_players_csv(uploaded)
                st.success(f"Importación completada: {result['added']} jugadores añadidos; {result['skipped']} omitidos por existir previamente.")
                if result["skipped_names"]:
                    st.warning("Ya estaban registrados: " + ", ".join(result["skipped_names"]))
                st.rerun()
        except Exception as exc:
            st.error(f"No se pudo validar/importar el archivo: {exc}")
    if players:
        st.download_button("Descargar jugadores (CSV)", data=export_players_csv(), file_name="football_scouting_players_backup.csv", mime="text/csv")
        st.download_button(
            "Descargar jugadores para editar y volver a importar (CSV)",
            data=export_players_import_template(),
            file_name="football_scouting_players_importable.csv",
            mime="text/csv",
        )
    if list_players():
        st.download_button("Descargar evaluaciones (CSV)", data=export_evaluations_csv(), file_name="football_scouting_evaluations.csv", mime="text/csv")
    if list_matches():
        st.download_button("Descargar partidos y observaciones (CSV)", data=export_matches_csv(), file_name="football_scouting_matches.csv", mime="text/csv")
    st.download_button("Descargar evaluaciones por rol (CSV)", data=export_role_evaluations_csv(), file_name="football_scouting_role_evaluations.csv", mime="text/csv")
    st.download_button("Descargar auditorías de jugadores (CSV)", data=export_player_audits_csv(), file_name="football_scouting_player_audits.csv", mime="text/csv")
    st.download_button("Descargar estadísticas por temporada (CSV)", data=export_player_season_stats_csv(), file_name="football_scouting_season_stats.csv", mime="text/csv")
    st.caption(f"Almacenamiento activo: {get_storage_backend()}. Para una copia completa, descarga los seis CSV antes de migrar.")

    st.divider()
    st.markdown("#### Importar auditoría y estadísticas con fuentes")
    st.caption("El JSON debe incluir para cada jugador los campos de auditoría y líneas estadísticas con temporada, competición, proveedor y URL. Se actualiza por jugador y por combinación de temporada/competición/proveedor; no duplica líneas al repetir el archivo.")
    audit_stats_file = st.file_uploader("Subir auditoría y estadísticas (JSON)", type=["json"], key="player_audit_stats_json")
    if audit_stats_file is not None and st.button("Importar auditoría y estadísticas", type="primary", key="import_audit_stats"):
        try:
            result = import_player_audit_stats_json(audit_stats_file)
            st.success(f"Lote {result['batch_id']}: {result['audit_records']} fichas de auditoría y {result['stat_lines']} líneas estadísticas guardadas.")
            if result["skipped"]:
                st.warning("Registros omitidos: " + " · ".join(result["skipped"]))
            st.rerun()
        except Exception as exc:
            st.error(f"No se pudo importar la auditoría: {exc}")

    st.divider()
    st.markdown("#### Cargar evaluaciones auditadas")
    st.caption("Importa un JSON preparado con las cinco dimensiones individuales y los indicadores de rol ya definidos en la matriz. La carga es idempotente por batch_id: repetir el mismo archivo no duplica esas evaluaciones.")
    evaluation_file = st.file_uploader("Subir evaluaciones de scouting (JSON)", type=["json"], key="scouting_evaluations_json")
    if evaluation_file is not None and st.button("Importar evaluaciones auditadas", type="primary"):
        try:
            result = import_scouting_evaluations_json(evaluation_file)
            st.success(f"Lote {result['batch_id']}: {result['individual_added']} evaluaciones individuales y {result['role_added']} evaluaciones por rol añadidas.")
            if result["skipped"]:
                st.warning("Registros omitidos: " + " · ".join(result["skipped"]))
            st.rerun()
        except Exception as exc:
            st.error(f"No se pudo importar el lote: {exc}")

