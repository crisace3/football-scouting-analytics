"""Data quality, imports, exports and dossier refresh."""
import pandas as pd
import streamlit as st

from src.analytics import AUDIT_LABELS, CONFIDENCE_LABELS, SCOPE_LABELS
from src.db import (
    export_evaluations_csv, export_matches_csv, export_pipeline_csv, export_player_audits_csv,
    export_player_scouting_reports_csv, export_player_season_stats_csv, export_players_csv,
    export_players_import_template, export_role_evaluations_csv, get_storage_backend,
    import_player_audit_stats_json, import_players_csv, import_scouting_evaluations_json,
    list_all_player_season_stats, list_matches, list_player_audits, list_players, upsert_player_audit,
)
from src.reporting import generate_missing_desk_reports
from src.ui import theme


def _audit(players):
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
            "Confianza": CONFIDENCE_LABELS.get((audit or {}).get("confidence", "low"), "Baja"),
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
                "Ámbito": SCOPE_LABELS.get(line.get("sample_scope"), line.get("sample_scope", "")),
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
            list(AUDIT_LABELS), default=list(AUDIT_LABELS), format_func=AUDIT_LABELS.get,
        )
        st.dataframe(
            audit_df[audit_df["Estado"].isin(status_filter)].replace({"Estado": AUDIT_LABELS}),
            width="stretch", hide_index=True, placeholder="—"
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
        st.dataframe(stats_df, width="stretch", hide_index=True, placeholder="—",
                     column_config={"Fuente": st.column_config.LinkColumn("Fuente", display_text="Consultar")})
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
            audit_view = {"Fecha de nacimiento": audit.get("date_of_birth") or "Sin verificar", "Edad a fecha de corte": audit.get("age_at_cutoff") or "Sin verificar", "Equipo actual": audit.get("playing_team") or "Sin verificar", "Club propietario": audit.get("owning_club") or "No indicado", "Posición verificada": audit.get("verified_position") or "Sin verificar", "Pierna dominante": audit.get("preferred_foot") or "Sin verificar", "Estado de verificación": {"pending":"Pendiente","partial":"Parcial","verified":"Verificado","conflict":"En conflicto"}.get(audit.get("verification_status"),"Pendiente"), "Confianza": CONFIDENCE_LABELS.get(audit.get("confidence"),"Baja"), "Discrepancias": audit.get("discrepancies") or [], "Notas": audit.get("notes") or "—"}
            st.dataframe(pd.DataFrame([audit_view]), width="stretch", hide_index=True)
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
            status = s5.selectbox("Estado", status_options, index=status_options.index(audit.get("verification_status") or "pending"), format_func=AUDIT_LABELS.get)
            confidence = s6.selectbox("Confianza", confidence_options, index=confidence_options.index(audit.get("confidence") or "low"), format_func=lambda value: CONFIDENCE_LABELS.get(value, value))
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
            st.dataframe(pd.DataFrame(selected_stats).rename(columns={"season":"Temporada","competition":"Competición","team":"Equipo","appearances":"Partidos","starts":"Titularidades","minutes":"Minutos","goals":"Goles","assists":"Asistencias","saves":"Paradas","clean_sheets":"Porterías a cero","provider":"Proveedor","source_url":"Fuente","sample_scope":"Ámbito de muestra"}), width="stretch", hide_index=True)


def _transfer(players, pipeline_available):
    st.markdown("Sube un CSV con las columnas: `name, team, position, age, foot, competition, notes`.")
    st.info("Admite lotes de 1 a 500 jugadores con las 7 columnas indicadas. Valida edades de 18–25, posiciones y nombres; omite duplicados por nombre normalizado.")
    uploaded = st.file_uploader("Subir CSV de jugadores", type=["csv"])
    if uploaded is not None:
        try:
            preview = pd.read_csv(uploaded, encoding="utf-8-sig")
            uploaded.seek(0)
            st.caption(f"Vista previa: {len(preview)} filas · {len(preview.columns)} columnas")
            st.dataframe(preview.head(10), width="stretch", hide_index=True)
            if st.button("Importar jugadores"):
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
    st.download_button("Descargar informes de scouting (CSV)", data=export_player_scouting_reports_csv(), file_name="football_scouting_reports.csv", mime="text/csv")
    if pipeline_available:
        st.download_button("Descargar seguimiento (CSV)", data=export_pipeline_csv(), file_name="football_scouting_pipeline.csv", mime="text/csv")
    st.caption(f"Almacenamiento activo: {get_storage_backend()}. Para una copia completa, descarga todos los CSV antes de migrar.")

    st.divider()
    st.markdown("#### Importar auditoría y estadísticas con fuentes")
    st.caption("El JSON debe incluir para cada jugador los campos de auditoría y líneas estadísticas con temporada, competición, proveedor y URL. Se actualiza por jugador y por combinación de temporada/competición/proveedor; no duplica líneas al repetir el archivo.")
    audit_stats_file = st.file_uploader("Subir auditoría y estadísticas (JSON)", type=["json"], key="player_audit_stats_json")
    if audit_stats_file is not None and st.button("Importar auditoría y estadísticas", key="import_audit_stats"):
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
    if evaluation_file is not None and st.button("Importar evaluaciones auditadas"):
        try:
            result = import_scouting_evaluations_json(evaluation_file)
            st.success(f"Lote {result['batch_id']}: {result['individual_added']} evaluaciones individuales y {result['role_added']} evaluaciones por rol añadidas.")
            if result["skipped"]:
                st.warning("Registros omitidos: " + " · ".join(result["skipped"]))
            st.rerun()
        except Exception as exc:
            st.error(f"No se pudo importar el lote: {exc}")


def render(records, pipeline_available):
    theme.header("Administración", "Datos y calidad", "Trazabilidad, copias de seguridad e importaciones.")
    audit_tab, transfer_tab, report_tab = st.tabs(["Auditoría y estadísticas", "Importar / exportar", "Dossiers"])
    players = list_players()
    with audit_tab:
        _audit(players)
    with transfer_tab:
        _transfer(players, pipeline_available)
    with report_tab:
        theme.note("Los dossiers se generan a partir de la ficha, la auditoría y las estadísticas. Actualízalos después de cambiar datos.")
        if st.button("Actualizar dossiers con los datos más recientes"):
            refreshed = generate_missing_desk_reports(force=True)
            st.success(f"Dossiers actualizados: {refreshed['created']} jugadores.")
