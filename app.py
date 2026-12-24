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
    export_role_evaluations_csv, export_player_audits_csv, export_player_season_stats_csv, export_player_scouting_reports_csv, export_players_import_template, is_supabase_configured, get_storage_backend,
    list_player_scouting_reports
)
from src.reporting import generate_missing_desk_reports
from src.scoring import calculate_overall, CATEGORY_FIELDS
from src.auth import verify_app_password

CONFIDENCE_LABELS = {"low": "Baja", "medium": "Media", "high": "Alta"}
PRIORITY_LABELS = {
    "priority_watch": "Prioridad alta",
    "watch": "Seguimiento",
    "monitor": "Monitorizar",
    "insufficient_evidence": "Evidencia insuficiente",
    "not_a_fit": "No encaja",
}

st.set_page_config(page_title="Scouting Intelligence | Recruitment & Performance", page_icon="⚽", layout="wide")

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
    st.title("SCOUTING INTELLIGENCE")
    st.caption("RECRUITMENT · PERFORMANCE · ANALYSIS")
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

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--fm-bg:#071522;--fm-panel:#102638;--fm-line:#315168;--fm-green:#9bd34a;--fm-text:#eaf1f5}
.stApp{background:linear-gradient(180deg,#071522,#0b2030 55%,#071522);color:var(--fm-text);font-family:'DM Sans',sans-serif}
[data-testid="stHeader"]{background:rgba(7,21,34,.92)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#091a29,#10283a);border-right:1px solid #29465b}
[data-testid="stSidebar"] *{color:#e4edf2}
[data-testid="stSidebar"] [data-testid="stRadio"]>label{color:#9fb4c0!important;font-size:.72rem!important;font-weight:800!important;letter-spacing:.13em!important}
[data-testid="stSidebar"] [role="radiogroup"]{gap:5px}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:9px 11px;border:1px solid transparent;border-radius:8px;background:rgba(255,255,255,.025)}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:#1b3a4e;border-color:#36566a}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(90deg,rgba(155,211,74,.18),rgba(155,211,74,.05));border-color:#6e9e3b;box-shadow:inset 3px 0 #9bd34a}
h1,h2,h3,h4{font-family:'Manrope',sans-serif!important;letter-spacing:-.025em;color:#f2f6f8!important}
h1{font-size:1.9rem!important}h2{font-size:1.45rem!important}h3{font-size:1.12rem!important}
[data-testid="stMetric"]{background:linear-gradient(145deg,#173247,#102638);border:1px solid #315168;border-radius:10px;padding:14px 16px}
[data-testid="stMetricLabel"]{color:#a9bdc8!important;font-size:.72rem!important;text-transform:uppercase;letter-spacing:.09em}
[data-testid="stMetricValue"]{color:#f4f8fa!important;font-family:'Manrope',sans-serif}
.stButton>button,.stDownloadButton>button,[data-testid="stFormSubmitButton"]>button{border:1px solid #9bd34a!important;background:#9bd34a!important;color:#102130!important;font-weight:800!important;border-radius:7px!important}
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stSelectbox"] div[data-baseweb="select"],[data-testid="stNumberInput"] input{background:#0d2030!important;border-color:#34546a!important;color:#edf4f7!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{border:1px solid #2b485d;border-radius:9px;overflow:hidden;background:#102437}
[data-testid="stDataFrame"] [role="columnheader"]{background:#1b394d!important;color:#dce8ed!important;font-weight:800!important}
[data-testid="stDataFrame"] [role="gridcell"]{color:#e0e9ed!important}
[data-testid="stTabs"] button{color:#aebfc8!important;font-weight:700!important}
[data-testid="stTabs"] button[aria-selected="true"]{color:#b5e66c!important;border-bottom-color:#9bd34a!important}
[data-testid="stExpander"]{border:1px solid #2b485d!important;border-radius:9px!important;background:rgba(16,36,55,.7)}
[data-testid="stProgress"]>div>div{background:#9bd34a!important}
hr{border-color:#29465b!important}
.scout-brand{padding:14px 10px 20px;border-bottom:1px solid #29465b;margin-bottom:17px}
.scout-brand-mark{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:8px;background:linear-gradient(135deg,#9bd34a,#d2e89c);color:#102130;font-size:21px;font-weight:900;margin-right:10px;vertical-align:middle}
.scout-brand-name{display:inline-block;vertical-align:middle;font:800 14px Manrope,sans-serif;letter-spacing:.06em;color:#f2f7fa}
.scout-brand-sub{margin:9px 0 0 49px;color:#93aab7;font-size:10px;letter-spacing:.15em;text-transform:uppercase}
.scout-hero{padding:17px 22px;border:1px solid #315168;border-left:4px solid #9bd34a;border-radius:9px;background:linear-gradient(100deg,#173449,#102638);margin:4px 0 22px}
.scout-kicker{color:#b5e66c;text-transform:uppercase;font-size:10px;letter-spacing:.18em;font-weight:800}
.scout-hero-title{font:800 clamp(21px,2.7vw,30px) Manrope,sans-serif;color:#f5f8fa;margin:5px 0 3px}
.scout-hero-copy{color:#b0c1ca;font-size:13px}
.scout-section{color:#b5e66c;font-size:10px;letter-spacing:.16em;font-weight:800;text-transform:uppercase;margin:13px 0 7px}
.scout-card{background:linear-gradient(145deg,#173247,#102638);border:1px solid #315168;border-radius:10px;padding:16px 18px;margin:7px 0}
.scout-card-title{color:#f2f7fa;font:700 15px Manrope,sans-serif}.scout-muted{color:#a8bbc5;font-size:12px}
.scout-score{color:#b5e66c;font:800 29px Manrope,sans-serif}
.scout-player-strip{background:#122b3e;border:1px solid #315168;border-radius:9px;padding:12px 15px;margin:5px 0 16px}
.scout-player-name{color:#f5f8fa;font:800 18px Manrope,sans-serif}.scout-player-meta{color:#a9bdc8;font-size:12px;margin-top:3px}
.scout-footer{border-top:1px solid #29465b;margin-top:38px;padding:15px 2px 6px;color:#8097a5;font-size:10px;letter-spacing:.13em;text-transform:uppercase}
a{color:#b5d98a!important}
</style>
<div class="scout-brand"><span class="scout-brand-mark">S</span><span class="scout-brand-name">SCOUTING<br>INTELLIGENCE</span><div class="scout-brand-sub">Captación · Rendimiento · Análisis</div></div>
<div class="scout-hero"><div class="scout-kicker">Departamento de captación y rendimiento</div><div class="scout-hero-title">INTELIGENCIA DE SCOUTING DE FÚTBOL</div><div class="scout-hero-copy">Análisis de jugadores · Perfiles de rol · Captación basada en evidencias</div></div>
""", unsafe_allow_html=True)

init_db()
players = list_players()
reports = list_player_scouting_reports()
report_generation = {"created": 0}
if len(reports) < len(players) or any(r.get("report_version") != "desk-scout-v15" for r in reports):
    report_generation = generate_missing_desk_reports()
    reports = list_player_scouting_reports()
reports_by_id = {r["player_id"]: r for r in reports}
page = st.sidebar.radio(
    "DEPARTAMENTOS",
    ["Centro de mando", "Jugadores", "Informes de scouting", "Evaluación técnica", "Matriz por posición", "Comparador", "Auditoría y estadísticas", "Partidos y observaciones", "Importar / exportar"]
)

if page == "Centro de mando":
    st.subheader("Resumen de scouting")
    audit_snapshot = list_player_audits()
    stat_snapshot = list_all_player_season_stats()
    evaluated = [p for p in players if float(p.get("overall") or 0) > 0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jugadores", len(players))
    c2.metric("Dossiers", len(reports))
    c3.metric("Con estadísticas de liga", len({row.get("player_id") for row in stat_snapshot if row.get("sample_scope") == "league"}))
    c4.metric("Partidos analizados", len(list_matches()))
    st.caption(
        f"Auditoría: {sum(1 for a in audit_snapshot if a.get('verification_status') == 'pending')} pendientes · "
        f"{sum(1 for a in audit_snapshot if a.get('verification_status') == 'partial')} parciales · "
        f"{sum(1 for a in audit_snapshot if a.get('verification_status') == 'conflict')} en conflicto. "
        f"Estadísticas con fuente: {len(stat_snapshot)} líneas."
    )
    r1, r2 = st.columns(2)
    r1.metric("Evaluaciones observacionales", len(evaluated))
    scored = [r for r in reports if r.get("current_level_score") is not None]
    r2.metric("Índices estadísticos parciales", len(scored))
    if evaluated:
        avg = round(sum(float(p["overall"]) for p in evaluated) / len(evaluated), 1)
        st.metric("Media de evaluación observacional", f"{avg:.1f}/10")
    else:
        st.info("La evaluación observacional se mantiene separada del análisis de escritorio: no se inventan notas de vídeo.")
    if players:
        df = pd.DataFrame(players)
        st.subheader("Jugadores por posición")
        pos = df["position"].fillna("Sin posición").value_counts().rename_axis("Posición").reset_index(name="Jugadores")
        st.plotly_chart(px.bar(pos, x="Posición", y="Jugadores", template="plotly_dark", color_discrete_sequence=["#a3e635"]), use_container_width=True)
        players_by_id = {p["id"]: p for p in players}
        st.subheader("Radar de seguimiento · producción estadística")
        st.caption("Ordenado por índice parcial de producción o rendimiento de portería dentro de la muestra disponible por posición. No es una nota global ni una recomendación automática de fichaje.")
        watchlist = sorted(scored, key=lambda item: float(item.get("current_level_score") or 0), reverse=True)[:10]
        if watchlist:
            watch_df = pd.DataFrame([{
                "Jugador": players_by_id.get(r["player_id"], {}).get("name", ""),
                "Equipo": players_by_id.get(r["player_id"], {}).get("team", ""),
                "Posición": players_by_id.get(r["player_id"], {}).get("position", ""),
                "Rol de trabajo": r.get("role", ""),
                "Índice parcial": r.get("current_level_score"),
                "Confianza": CONFIDENCE_LABELS.get(r.get("confidence", "low"), "Baja"),
                "Prioridad de vídeo": PRIORITY_LABELS.get(r.get("recommendation", "monitor"), "Monitorizar"),
            } for r in watchlist])
            st.dataframe(watch_df, use_container_width=True, hide_index=True)
        else:
            st.info("Aún no existe una muestra estadística suficiente para construir el radar.")
        st.subheader("Evaluaciones observacionales")
        if evaluated:
            top = pd.DataFrame(evaluated).sort_values("overall", ascending=False).head(10)
            st.dataframe(top[["name", "team", "position", "age", "overall"]].rename(columns={"name":"Jugador","team":"Equipo","position":"Posición","age":"Edad","overall":"Valoración global"}), use_container_width=True, hide_index=True)
        else:
            st.caption("Las notas técnicas ponderadas aparecerán tras registrar observaciones de partido o vídeo.")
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
        df["Rol de scouting"] = df["id"].map(lambda pid: reports_by_id.get(pid, {}).get("role", "Pendiente"))
        df["Índice de producción"] = df["id"].map(lambda pid: reports_by_id.get(pid, {}).get("current_level_score"))
        df["Seguimiento"] = df["id"].map(lambda pid: PRIORITY_LABELS.get(reports_by_id.get(pid, {}).get("recommendation", "insufficient_evidence"), "Evidencia insuficiente"))
        st.caption(f"{len(df)} jugadores coinciden con los filtros.")
        st.dataframe(df[["id", "name", "team", "position", "age", "foot", "competition", "Rol de scouting", "Índice de producción", "Seguimiento", "overall"]].rename(columns={"id":"ID","name":"Jugador","team":"Equipo","position":"Posición","age":"Edad","foot":"Pierna dominante","competition":"Competición","overall":"Evaluación observacional"}), use_container_width=True, hide_index=True)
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
               confirm_delete = st.checkbox(
            f'Confirmo que quiero eliminar a {selected["name"]} y todos sus datos asociados (no se puede deshacer)',
            key=f'confirm_delete_{selected["id"]}',
        )
        if st.button("Eliminar jugador seleccionado", type="secondary", disabled=not confirm_delete):
            delete_player(selected["id"])
            st.warning("Jugador eliminado.")
            st.rerun()
    else:
        st.info("No hay jugadores registrados todavía.")

elif page == "Evaluación técnica":
    st.subheader("Evaluación técnica")
    st.caption("Ficha individual con datos de contexto, matriz estimada y evaluación observacional claramente diferenciadas.")
    if not players:
        st.info("Primero registra un jugador en la sección Jugadores.")
    else:
        labels = {f'{p["name"]} · {p.get("position") or "Sin posición"} · {p.get("team") or "Sin equipo"}': p for p in players}
        selected = st.selectbox("Jugador", list(labels), key="technical_player")
        chosen = labels[selected]
        desk = reports_by_id.get(chosen["id"], {})
        from src.role_profiles import get_role_profile, get_roles
        pos = chosen.get("position")
        available_roles = get_roles(pos) if pos in ("POR","DFC","LD","LI","MC","MCD","MP","ED","EI","DC") else []
        role = desk.get("role") if desk.get("role") in available_roles else (available_roles[0] if available_roles else "Rol pendiente")
        profile = get_role_profile(pos, role) if available_roles else None
        snap = desk.get("stats_snapshot") or {}
        st.markdown(f'<div class="scout-player-strip"><div class="scout-player-name">{chosen["name"]}</div><div class="scout-player-meta">{chosen.get("team") or "Equipo pendiente"} · {pos or "Posición pendiente"} · {chosen.get("age") or "Edad no registrada"} años · {chosen.get("competition") or "Competición pendiente"} · Rol: {role}</div></div>', unsafe_allow_html=True)
        m1,m2,m3,m4=st.columns(4)
        m1.metric("Índice estadístico parcial",f'{float(desk["current_level_score"]):.2f}/10' if desk.get("current_level_score") is not None else "Sin índice")
        m2.metric("Confianza del informe",CONFIDENCE_LABELS.get(desk.get("confidence","low"),"Baja"))
        m3.metric("Partidos en muestra",snap.get("appearances") if snap.get("appearances") is not None else "N/D")
        m4.metric("Minutos en muestra",snap.get("minutes") if snap.get("minutes") is not None else "N/D")
        st.caption("Las puntuaciones de matriz son estimaciones razonadas a partir de estadísticas y perfiles públicos. No son observaciones de vídeo ni una nota global objetiva.")
        t2,t1,t3,t4=st.tabs(["Matriz estimada","Perfil y evidencia","Evaluación observacional","Historial"])
        with t1:
            l,r=st.columns(2)
            with l:
                st.markdown("#### Resumen técnico")
                st.write(desk.get("technical_summary") or "Sin resumen técnico.")
                st.markdown("#### Fortalezas documentadas")
                for item in desk.get("strengths") or []: st.markdown(f"- {item}")
                st.markdown("#### Perfil táctico")
                st.write(desk.get("tactical_summary") or "Pendiente de ampliar con observación.")
            with r:
                st.markdown("#### Estadísticas de temporada")
                lines=snap.get("all_competitions") or ([snap] if snap else [])
                if lines:
                    stat_df=pd.DataFrame([{"Temporada":x.get("season") or "—","Competición":x.get("competition") or "—","Equipo":x.get("team") or chosen.get("team") or "—","Partidos":x.get("appearances"),"Titularidades":x.get("starts"),"Minutos":x.get("minutes"),"Goles":x.get("goals"),"Asistencias":x.get("assists"),"Proveedor":x.get("provider") or "—"} for x in lines])
                    st.dataframe(stat_df,use_container_width=True,hide_index=True)
                else: st.info("No hay estadísticas de temporada importadas.")
                st.markdown("#### Aspectos a comprobar en vídeo")
                for item in desk.get("development_priorities") or []: st.markdown(f"- {item}")
            st.markdown("#### Limitaciones")
            for item in desk.get("data_limitations") or []: st.warning(item)
            st.markdown("#### Fuentes")
            if desk.get("source_urls"):
                for url in desk["source_urls"]: st.markdown(f"- [Consultar fuente]({url})")
            else: st.caption("Sin enlaces de fuente asociados.")
        with t2:
            if not profile: st.warning("No hay perfil posicional disponible.")
            else:
                st.markdown(f'#### {profile["name"]}')
                st.write(profile["description"])
                scores=desk.get("criterion_scores") or {}
                rows=[]; total=0.0; weight_total=0.0
                for c in profile["criteria"]:
                    name=c["criterion"]; item=scores.get(name) or {}; score=item.get("score"); weight=float(c["weight"])
                    if score is not None: total+=float(score)*weight; weight_total+=weight
                    rows.append({"Criterio":name,"Valoración":f"{float(score):.1f}/10" if score is not None else "Pendiente","Peso":f"{weight:.0f}%","Confianza":{"low":"Baja","medium":"Media","high":"Alta"}.get(item.get("confidence"),"Baja"),"Base de estimación":item.get("metric") or "Perfil público / estimación prudente","Muestra":item.get("sample") or "—","Proveedor":item.get("provider") or "—"})
                if weight_total:
                    st.metric("Media ponderada estimada",f"{total/weight_total:.2f}/10")
                    st.caption(f"Cobertura ponderada: {weight_total:.0f}% de los pesos del rol. No equivale a una calificación observacional.")
                st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
                st.markdown("#### Barras por criterio")
                for c in profile["criteria"]:
                    name=c["criterion"]; item=scores.get(name) or {}; score=item.get("score")
                    st.markdown(f'**{name}** · {f"{float(score):.1f}/10" if score is not None else "Pendiente"} · peso {c["weight"]}%')
                    st.progress(max(0.0,min(1.0,float(score)/10)) if score is not None else 0.0)
                    confidence={"low":"Baja","medium":"Media","high":"Alta"}.get(item.get("confidence"),"Baja")
                    st.caption(f'{item.get("explanation") or "Sin explicación registrada."} Confianza: {confidence} · {item.get("metric") or "Estimación de perfil"} · muestra {item.get("sample") or "no disponible"}.')
                    if item.get("source_url"): st.markdown(f'[Fuente: {item.get("provider") or "consultar proveedor"}]({item["source_url"]})')
        with t3:
            st.warning("Registro manual independiente. Puntúa solo después de revisar partidos completos o secuencias de vídeo.")
            history=get_evaluations(chosen["id"]); latest=history[0] if history else {}
            with st.form("evaluation"):
                scores={}; cols=st.columns(2)
                for i,(field,label) in enumerate(CATEGORY_FIELDS.items()):
                    default=int(round(float(latest.get(field,5)))) if latest.get(field) is not None else 5
                    with cols[i%2]: scores[field]=st.slider(label,1,10,max(1,min(10,default)),key=f"technical_{chosen['id']}_{field}")
                evaluator=st.text_input("Analista responsable",value=latest.get("evaluator") or "")
                context=st.text_input("Contexto (partido, rival, fecha y competición)")
                comments=st.text_area("Observaciones cualitativas")
                st.caption("Si no existe una evaluación anterior, el 5 es solo el valor inicial del formulario; no es una nota asignada al jugador.")
                if st.form_submit_button("Guardar evaluación observacional",type="primary"):
                    add_evaluation(chosen["id"],scores,evaluator.strip(),context.strip(),comments.strip())
                    st.success("Evaluación observacional guardada."); st.rerun()
        with t4:
            history=get_evaluations(chosen["id"])
            if history:
                rows=[{"Fecha":x.get("created_at") or "—","Analista":x.get("evaluator") or "—","Contexto":x.get("context") or "—","Técnica":x.get("technical"),"Táctica":x.get("tactical"),"Físico":x.get("physical"),"Mental":x.get("mental"),"Toma de decisiones":x.get("decision_making"),"Valoración global":x.get("overall")} for x in history]
                st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
                latest=history[0]; vals={k:latest[k] for k in CATEGORY_FIELDS}
                st.metric("Última valoración global observacional",f'{calculate_overall(vals):.2f}/10')
            else: st.info("Este jugador todavía no tiene evaluaciones observacionales guardadas.")

elif page == "Matriz por posición":
    from src.role_profiles import POSITIONS, get_roles, get_role_profile

    st.subheader("Matriz de scouting por posición y rol")
    st.caption(
        "La matriz muestra una estimación razonada de cada criterio, combinando estadísticas públicas, perfil individual contrastado y contexto del rol. Cada nota incluye nivel de confianza y explicación; no equivale a observación de vídeo."
    )
    if not players:
        st.info("Primero registra un jugador en la sección Jugadores.")
    else:
        left, middle, right = st.columns(3)
        position = left.selectbox("Posición", list(POSITIONS), format_func=lambda p: POSITIONS[p]["label"])
        eligible = [p for p in players if p.get("position") == position]
        if not eligible:
            st.warning("No hay jugadores registrados con esta posición. Añade o actualiza un jugador para continuar.")
        else:
            chosen_player = middle.selectbox(
                "Jugador", eligible,
                format_func=lambda p: f'{p["name"]} · {p.get("team") or "Sin equipo"}',
                key=f"matrix_player_{position}"
            )
            desk = reports_by_id.get(chosen_player["id"])
            role_names = get_roles(position)
            recommended_role = desk.get("role") if desk and desk.get("role") in role_names else role_names[0]
            role = right.selectbox("Rol específico", role_names, index=role_names.index(recommended_role), key=f"matrix_role_{chosen_player['id']}")
            profile = get_role_profile(position, role)

            if desk:
                desk_score = f'{desk["current_level_score"]:.2f}/10' if desk.get("current_level_score") is not None else "N/D"
                st.info(
                    f'Rol de trabajo recomendado: {desk.get("role")} · Índice estadístico parcial: {desk_score} · '
                    f'Confianza: {CONFIDENCE_LABELS.get(desk.get("confidence","low"), "Baja")}. '
                    "El índice no sustituye la valoración observacional."
                )
                snap = desk.get("stats_snapshot") or {}
                if snap:
                    stat_line = f'{snap.get("appearances") or 0} PJ · {snap.get("minutes") or 0} min · {snap.get("goals") or 0} G · {snap.get("assists") or 0} A'
                    st.caption(f'Muestra de referencia: {snap.get("competition", "competición no especificada")} · {stat_line} · {snap.get("provider", "fuente pendiente")}.')
                for item in desk.get("development_priorities", []):
                    st.caption(item)
                with st.expander("Fuentes y límites de la valoración"):
                    for url in desk.get("source_urls", []):
                        st.markdown(f"- [{url}]({url})")
                    for limitation in desk.get("data_limitations", []):
                        st.write("• " + limitation)

            st.markdown(f"### {profile['name']}")
            st.write(profile["description"])
            matrix = pd.DataFrame(profile["criteria"])
            matrix["Peso"] = matrix["weight"].map(lambda value: f"{value}%")
            matrix = matrix.rename(columns={"criterion": "Indicador", "description": "Qué observar"})
            st.dataframe(matrix[["Indicador", "Qué observar", "Peso"]], use_container_width=True, hide_index=True)

            st.markdown("#### Valoración técnica estimada · estadísticas y perfil contrastado")
            desk_scores = (desk or {}).get("criterion_scores") or {}
            documentary_rows = []
            weighted_sum = 0.0
            scored_weight = 0
            for criterion in profile["criteria"]:
                name = criterion["criterion"]
                item = desk_scores.get(name) or {}
                score = item.get("score")
                if score is not None:
                    weight = float(item.get("weight", criterion["weight"]))
                    weighted_sum += float(score) * weight
                    scored_weight += weight
                documentary_rows.append({
                    "Indicador": name,
                    "Nota documental": f'{float(score):.2f}/10' if score is not None else "N/D",
                    "Peso": f'{criterion["weight"]}%',
                    "Métrica utilizada": item.get("metric") or "Sin métrica directa",
                    "Muestra": item.get("sample") or 0,
                    "Proveedor": item.get("provider") or "—",
                    "Estado": "Proxy estadístico" if score is not None else "Evidencia insuficiente",
                })
            if scored_weight:
                st.metric("Índice documental parcial (solo criterios medibles)", f'{weighted_sum / scored_weight:.2f}/10')
                st.caption(f'Cobertura de peso con evidencia directa: {scored_weight}% de la matriz. No se extrapola al 100% ni se interpreta como nota global.')
            else:
                st.info("Aún no hay estadísticas compatibles con los criterios de este rol; no se asigna una nota artificial.")
            st.dataframe(pd.DataFrame(documentary_rows), use_container_width=True, hide_index=True)

            st.markdown("#### Barras de rendimiento documental por criterio")
            st.caption(
                "Cada barra contiene una estimación razonada sobre 10. Cuando existe una estadística directa, tiene prioridad; cuando no existe, se estima prudentemente a partir del perfil individual contrastado y se reduce la confianza. No es una nota observacional de vídeo."
            )
            for criterion in profile["criteria"]:
                name = criterion["criterion"]
                item = desk_scores.get(name) or {}
                score = item.get("score")
                if score is not None:
                    st.markdown(f'**{name}** · {float(score):.2f}/10 · peso {criterion["weight"]}%')
                    st.progress(max(0.0, min(1.0, float(score) / 10.0)))
                    st.caption(
                        f'{item.get("metric") or "Proxy estadístico"} · '
                        f'{item.get("provider") or "Fuente no indicada"} · '
                        f'muestra {item.get("sample") or 0} · '
                        f'{item.get("percentile") if item.get("percentile") is not None else "N/D"} percentil · confianza {item.get("confidence", "baja")}'
                    )
                else:
                    st.warning(f'No se ha cargado la estimación de {name}. Actualiza el informe del jugador.')

            with st.expander("Metodología y trazabilidad de cada puntuación"):
                for criterion in profile["criteria"]:
                    item = desk_scores.get(criterion["criterion"]) or {}
                    if item.get("score") is not None:
                        st.markdown(
                            f'**{criterion["criterion"]}** · {item.get("score")}/10 · '
                            f'{item.get("percentile")} percentil · {item.get("competition")} · '
                            f'{item.get("provider")} · muestra {item.get("sample")}'
                        )
                        st.caption(item.get("explanation", ""))
                        if item.get("source_url"):
                            st.markdown(f'[Consultar fuente]({item["source_url"]})')
                    else:
                        st.write(f'**{criterion["criterion"]}:** N/D — {item.get("explanation", "Sin métrica pública importada que mida directamente el criterio.")}')

            st.divider()
            with st.expander("Evaluación observacional manual · solo tras ver partidos o vídeo"):
                st.caption(
                    "Los controles manuales no son las notas estadísticas. Se guardan como una evaluación "
                    "independiente y solo deben modificarse después de observar acciones reales. El valor inicial "
                    "5 es un punto de partida del formulario, no una valoración del jugador."
                )
                with st.form("role_evaluation_form"):
                    role_scores = {}
                    for idx, criterion in enumerate(profile["criteria"]):
                        st.markdown(f'**{criterion["criterion"]}** · {criterion["weight"]}%')
                        st.caption(criterion["description"])
                        role_scores[criterion["criterion"]] = {
                            "score": st.slider(
                                f'Nota observacional · {criterion["criterion"]}', 1, 10, 5,
                                key=f'role_score_{position}_{role}_{idx}'
                            ),
                            "weight": criterion["weight"],
                        }
                    role_evaluator = st.text_input("Analista responsable")
                    role_context = st.text_input("Contexto (partido, rival, competición o periodo)")
                    role_comments = st.text_area("Observaciones cualitativas")
                    save_role = st.form_submit_button("Guardar evaluación observacional", type="primary")
                    if save_role:
                        weighted = add_role_evaluation(
                            chosen_player["id"], position, role, role_scores,
                            role_evaluator.strip(), role_context.strip(), role_comments.strip()
                        )
                        st.success(f"Evaluación observacional guardada. Nota ponderada: {weighted:.2f}/10")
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

elif page == "Informes de scouting":
    from src.role_profiles import get_role_profile
    st.subheader("Player intelligence · informes de la plantilla")
    st.caption("Cada dossier separa datos contrastados, inferencias de escritorio y aspectos que requieren vídeo. El índice estadístico parcial solo se muestra cuando existe una muestra utilizable; no equivale a una nota global del jugador.")
    if st.button("Actualizar dossiers con los datos más recientes"):
        refreshed = generate_missing_desk_reports(force=True)
        st.success(f"Dossiers actualizados: {refreshed['created']} jugadores.")
        st.rerun()
    report_rows = []
    players_by_id = {p["id"]: p for p in players}
    for report in reports:
        player = players_by_id.get(report["player_id"], {})
        snap = report.get("stats_snapshot") or {}
        criteria = report.get("criterion_scores") or {}
        profile = get_role_profile(player.get("position"), report.get("role"))
        profile_weights = {item["criterion"]: float(item["weight"]) for item in profile["criteria"]}
        scored = [(float(v["score"]), float(v.get("weight") or profile_weights.get(k) or 0)) for k, v in criteria.items() if isinstance(v, dict) and v.get("score") is not None]
        matrix_weight = sum(weight for _, weight in scored)
        matrix_score = round(sum(score * weight for score, weight in scored) / matrix_weight, 2) if matrix_weight else None
        report_rows.append({
            "Jugador": player.get("name", ""),
            "Equipo": player.get("team", ""),
            "Posición": player.get("position", ""),
            "Rol de trabajo": report.get("role", ""),
            "Matriz documental parcial": matrix_score,
            "Cobertura matriz": f'{matrix_weight:.0f}%',
            "Índice estadístico": report.get("current_level_score"),
            "PJ": snap.get("appearances"),
            "Minutos": snap.get("minutes"),
            "Confianza": CONFIDENCE_LABELS.get(report.get("confidence", "low"), "Baja"),
            "Cobertura ficha": f'{report.get("evidence_coverage", 0)}%',
            "Prioridad de vídeo": PRIORITY_LABELS.get(report.get("recommendation", "insufficient_evidence"), "Evidencia insuficiente"),
        })
    report_df = pd.DataFrame(report_rows)
    f1, f2, f3 = st.columns(3)
    q = f1.text_input("Buscar jugador / club", key="report_search")
    pos_options = ["Todas"] + sorted(report_df["Posición"].dropna().unique().tolist())
    pos_choice = f2.selectbox("Posición", pos_options, key="report_position")
    rec_options = ["Todas"] + sorted(report_df["Prioridad de vídeo"].dropna().unique().tolist())
    rec_choice = f3.selectbox("Seguimiento", rec_options, key="report_recommendation")
    filtered = report_df.copy()
    if q:
        filtered = filtered[filtered.astype(str).apply(lambda col: col.str.contains(q, case=False, na=False)).any(axis=1)]
    if pos_choice != "Todas":
        filtered = filtered[filtered["Posición"] == pos_choice]
    if rec_choice != "Todas":
        filtered = filtered[filtered["Prioridad de vídeo"] == rec_choice]
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button("Exportar informes (CSV)", data=filtered.to_csv(index=False).encode("utf-8-sig"), file_name="scouting_reports.csv", mime="text/csv")
    st.divider()
    report_labels = {
        f'{players_by_id[r["player_id"]]["name"]} · {players_by_id[r["player_id"]]["position"]}': r
        for r in reports if r["player_id"] in players_by_id
    }
    selected_report_label = st.selectbox("Abrir dossier completo", list(report_labels), key="open_report")
    selected_report = report_labels[selected_report_label]
    selected_player = players_by_id[selected_report["player_id"]]
    a, b, c, d, e = st.columns(5)
    a.metric("Índice estadístico", f'{selected_report["current_level_score"]:.2f}/10' if selected_report.get("current_level_score") is not None else "N/D")
    b.metric("Confianza", CONFIDENCE_LABELS.get(selected_report.get("confidence", "low"), "Baja"))
    c.metric("Cobertura de fuentes", f'{selected_report.get("evidence_coverage", 0)}%')
    d.metric("Prioridad de vídeo", PRIORITY_LABELS.get(selected_report.get("recommendation", "monitor"), "Monitorizar"))
    e.metric("Minutos analizados", (selected_report.get("stats_snapshot") or {}).get("minutes") or "N/D")
    st.markdown(f'<div class="scout-card"><div class="scout-section">Dossier · {selected_player.get("team","")}</div><div class="scout-card-title">{selected_player["name"]} · {selected_report.get("role","")}</div><p>{selected_report.get("evidence_summary","")}</p><p class="scout-muted">{selected_report.get("tactical_summary","")}</p></div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        st.markdown("#### Fortalezas documentadas")
        for item in selected_report.get("strengths", []): st.write("• " + item)
        st.markdown("#### Prioridades de desarrollo / vídeo")
        for item in selected_report.get("development_priorities", []): st.write("• " + item)
    with right:
        st.markdown("#### Informe técnico")
        st.write(selected_report.get("technical_summary", ""))
        st.markdown("#### Perfil físico")
        st.write(selected_report.get("physical_summary", ""))
        st.markdown("#### Toma de decisiones")
        st.write(selected_report.get("decision_summary", ""))
    season_lines = (selected_report.get("stats_snapshot") or {}).get("all_competitions") or []
    if season_lines:
        st.markdown("#### Rendimiento por competición · temporada 2026/27")
        season_df = pd.DataFrame([{
            "Temporada": line.get("season"), "Competición": line.get("competition"),
            "Equipo": line.get("team"), "PJ": line.get("appearances"),
            "Titularidades": line.get("starts"), "Minutos": line.get("minutes"),
            "Goles": line.get("goals"), "Asistencias": line.get("assists"),
            "Proveedor": line.get("provider"),
        } for line in season_lines])
        st.dataframe(season_df, use_container_width=True, hide_index=True)
    st.markdown("#### Limitaciones y alertas de auditoría")
    for item in selected_report.get("data_limitations", []): st.warning(item)
    st.markdown("#### Matriz documental automática")
    selected_criteria = selected_report.get("criterion_scores") or {}
    selected_profile = get_role_profile(selected_player.get("position"), selected_report.get("role"))
    selected_weights = {item["criterion"]: item["weight"] for item in selected_profile["criteria"]}
    st.dataframe(pd.DataFrame([{
        "Indicador": name,
        "Nota documental": f'{item.get("score")}/10' if item.get("score") is not None else "N/D",
        "Peso": f'{item.get("weight", selected_weights.get(name, 0))}%',
        "Métrica": item.get("metric") or "Sin métrica directa",
        "Proveedor": item.get("provider") or "—",
        "Fuente": item.get("source_url") or "—",
        "Evidencia": item.get("explanation") or "",
    } for name, item in selected_criteria.items()]), use_container_width=True, hide_index=True)
    st.markdown("#### Fuentes utilizadas")
    for url in selected_report.get("source_urls", []): st.markdown(f"- [{url}]({url})")

elif page == "Comparador":
    st.subheader("Comparador de jugadores")
    st.caption("Compara dos fichas completas: estadísticas, matriz por posición, evaluación técnica e informe de scouting.")
    if len(players) < 2:
        st.info("Registra al menos dos jugadores para utilizar el comparador.")
    else:
        labels = {f'{p["name"]} · {p.get("position") or "Sin posición"} · {p.get("team") or "Sin equipo"} · #{p["id"]}': p for p in players}
        options = list(labels)
        ca, cb = st.columns(2)
        with ca:
            st.markdown("#### Jugador A")
            la = st.selectbox("Buscar jugador A", options, key="compare_player_a")
        with cb:
            st.markdown("#### Jugador B")
            lb = st.selectbox("Buscar jugador B", options, index=min(1,len(options)-1), key="compare_player_b")
        pa, pb = labels[la], labels[lb]
        if pa["id"] == pb["id"]:
            st.warning("Selecciona dos jugadores diferentes.")
        else:
            from src.role_profiles import get_role_profile, get_roles
            def number(value):
                try: return float(value) if value is not None and value != "" else None
                except (TypeError, ValueError): return None
            def text_value(value):
                if value is None or value == "": return "No disponible"
                if isinstance(value, (list, tuple)): return " · ".join(str(x) for x in value) if value else "No disponible"
                return str(value)
            def bundle(player):
                report = reports_by_id.get(player["id"], {}) or {}
                evaluations = get_evaluations(player["id"])
                role_evaluations = get_role_evaluations(player["id"])
                stats = get_player_season_stats(player["id"])
                pos = player.get("position")
                roles = get_roles(pos) if pos in ("POR","DFC","LD","LI","MC","MCD","MP","ED","EI","DC") else []
                role = report.get("role") if report.get("role") in roles else (roles[0] if roles else "Rol general")
                profile = get_role_profile(pos, role) if roles else None
                saved_scores = report.get("criterion_scores") or {}
                matrix = []
                if profile:
                    for criterion in profile["criteria"]:
                        name = criterion["criterion"]; item = saved_scores.get(name) or {}
                        matrix.append({
                            "Criterio":name, "Nota":number(item.get("score")),
                            "Peso (%)":number(item.get("weight",criterion.get("weight"))),
                            "Confianza":{"low":"Baja","medium":"Media","high":"Alta"}.get(item.get("confidence"),"Baja"),
                            "Base":item.get("metric") or "Perfil público / estimación",
                            "Tipo":{"statistical":"Estadística directa","statistical_plus_estimate":"Estadística + estimación","reasoned_estimate":"Estimación razonada","estimate_low_sample":"Muestra reducida"}.get(item.get("assessment_type"),"Estimación documental"),
                            "Muestra":item.get("sample"), "Percentil":item.get("percentile"),
                            "Explicación":item.get("explanation") or "", "Proveedor":item.get("provider") or "",
                            "Fuente":item.get("source_url") or "",
                        })
                latest = evaluations[0] if evaluations else {}
                role_eval = next((x for x in role_evaluations if x.get("role") == role), None)
                manual = [{"Dimensión":label,"Nota":number(latest.get(field))} for field,label in CATEGORY_FIELDS.items()]
                if role_eval:
                    for name,value in (role_eval.get("scores") or {}).items():
                        manual.append({"Dimensión":f"{role} · {name}","Nota":number(value)})
                stat_rows = []
                for row in stats:
                    mins=number(row.get("minutes")); goals=number(row.get("goals")); assists=number(row.get("assists"))
                    stat_rows.append({
                        "Temporada":row.get("season") or "—","Competición":row.get("competition") or player.get("competition") or "—",
                        "Equipo":row.get("team") or player.get("team") or "—","Partidos":row.get("appearances"),
                        "Titularidades":row.get("starts"),"Minutos":row.get("minutes"),"Goles":row.get("goals"),
                        "Asistencias":row.get("assists"),"Goles/90":round(goals*90/mins,3) if goals is not None and mins and mins>0 else None,
                        "Asistencias/90":round(assists*90/mins,3) if assists is not None and mins and mins>0 else None,
                        "Proveedor":row.get("provider") or "—","Fuente":row.get("source_url") or "",
                    })
                return {"player":player,"report":report,"role":role,"profile":profile,"matrix":matrix,
                        "manual":manual,"latest":latest,"role_eval":role_eval,"stats":stat_rows}
            a,b=bundle(pa),bundle(pb)
            st.markdown("---")
            ca,cb=st.columns(2)
            for col,item in ((ca,a),(cb,b)):
                p,r=item["player"],item["report"]
                with col:
                    st.markdown(f'<div class="scout-player-strip"><div class="scout-player-name">{p["name"]}</div><div class="scout-player-meta">{p.get("team") or "Equipo pendiente"} · {p.get("position") or "Posición N/D"} · {p.get("age") or "Edad N/D"} años</div></div>',unsafe_allow_html=True)
                    col1,col2=st.columns(2)
                    col1.metric("Índice estadístico",f'{float(r["current_level_score"]):.2f}/10' if r.get("current_level_score") is not None else "N/D")
                    col2.metric("Potencial estimado",f'{float(r["potential_score"]):.2f}/10' if r.get("potential_score") is not None else "N/D")
                    st.caption(f'Rol: {item["role"]} · Confianza: {CONFIDENCE_LABELS.get(r.get("confidence","low"),"Baja")}')
            st.markdown("### Resumen de las dos fichas")
            overview=[]
            for title,getter in [
                ("Posición",lambda x:x["player"].get("position")),("Edad",lambda x:x["player"].get("age")),
                ("Equipo",lambda x:x["player"].get("team")),("Competición",lambda x:x["player"].get("competition")),
                ("Pierna dominante",lambda x:x["player"].get("foot")),("Rol",lambda x:x["role"]),
                ("Índice estadístico parcial",lambda x:x["report"].get("current_level_score")),
                ("Potencial estimado",lambda x:x["report"].get("potential_score")),
                ("Adecuación al rol",lambda x:x["report"].get("role_fit_score")),
                ("Cobertura de evidencia",lambda x:x["report"].get("evidence_coverage")),
                ("Confianza",lambda x:CONFIDENCE_LABELS.get(x["report"].get("confidence","low"),"Baja")),
                ("Recomendación",lambda x:PRIORITY_LABELS.get(x["report"].get("recommendation","insufficient_evidence"),"Evidencia insuficiente")),
                ("Fecha del informe",lambda x:x["report"].get("report_date")),
            ]:
                overview.append({"Indicador":title,pa["name"]:text_value(getter(a)),pb["name"]:text_value(getter(b))})
            st.dataframe(pd.DataFrame(overview),use_container_width=True,hide_index=True)

            st.markdown("### Estadísticas de temporada")
            stats_df=pd.DataFrame([{"Jugador":item["player"]["name"],**row} for item in (a,b) for row in item["stats"]])
            if not stats_df.empty:
                st.dataframe(stats_df,use_container_width=True,hide_index=True,column_config={
                    "Fuente":st.column_config.LinkColumn("Fuente",display_text="Consultar"),
                    "Goles/90":st.column_config.NumberColumn("Goles/90",format="%.3f"),
                    "Asistencias/90":st.column_config.NumberColumn("Asistencias/90",format="%.3f")})
                stat_options=["Goles/90","Asistencias/90","Minutos","Partidos","Goles","Asistencias"]
                stat_metric=st.selectbox("Indicador del gráfico estadístico",stat_options,key="compare_stat_metric")
                chart=stats_df[["Jugador","Temporada","Competición",stat_metric]].copy()
                chart[stat_metric]=pd.to_numeric(chart[stat_metric],errors="coerce")
                chart=chart.dropna(subset=[stat_metric])
                if not chart.empty:
                    chart["Muestra"]=chart["Temporada"].astype(str)+" · "+chart["Competición"].astype(str)
                    st.plotly_chart(px.bar(chart,x="Muestra",y=stat_metric,color="Jugador",barmode="group",text_auto=".2f",template="plotly_dark",title=stat_metric),use_container_width=True)
            else:
                st.info("No hay estadísticas de temporada importadas para estos jugadores.")

            st.markdown("### Matriz por posición")
            st.caption("Las puntuaciones de matriz son estimaciones documentales basadas en estadísticas y perfiles públicos, no notas observacionales.")
            ma={x["Criterio"]:x for x in a["matrix"]}; mb={x["Criterio"]:x for x in b["matrix"]}
            names=list(dict.fromkeys(list(ma)+list(mb)))
            if names:
                rows=[]
                for name in names:
                    xa,xb=ma.get(name,{}),mb.get(name,{})
                    rows.append({"Criterio":name,pa["name"]:xa.get("Nota"),pb["name"]:xb.get("Nota"),
                                 "Peso A":xa.get("Peso (%)"),"Peso B":xb.get("Peso (%)"),
                                 "Confianza A":xa.get("Confianza","N/D"),"Confianza B":xb.get("Confianza","N/D"),
                                 "Base A":xa.get("Base","N/D"),"Base B":xb.get("Base","N/D")})
                matrix_df=pd.DataFrame(rows)
                st.dataframe(matrix_df,use_container_width=True,hide_index=True)
                long=matrix_df.melt(id_vars=["Criterio"],value_vars=[pa["name"],pb["name"]],var_name="Jugador",value_name="Nota")
                long["Nota"]=pd.to_numeric(long["Nota"],errors="coerce"); long=long.dropna(subset=["Nota"])
                if not long.empty:
                    st.plotly_chart(px.bar(long,x="Criterio",y="Nota",color="Jugador",barmode="group",range_y=[0,10],text_auto=".1f",template="plotly_dark",title="Comparación de criterios de rol"),use_container_width=True)
                    if len(names)<=12:
                        st.plotly_chart(px.line_polar(long,r="Nota",theta="Criterio",color="Jugador",line_close=False,range_r=[0,10],template="plotly_dark",title="Radar de perfiles"),use_container_width=True)
                with st.expander("Detalle y trazabilidad de cada criterio"):
                    for item in (a,b):
                        st.markdown(f'**{item["player"]["name"]} · {item["role"]}**')
                        if item["matrix"]:
                            st.dataframe(pd.DataFrame(item["matrix"]),use_container_width=True,hide_index=True,column_config={"Fuente":st.column_config.LinkColumn("Fuente",display_text="Consultar")})
            else:
                st.info("No hay matrices posicionales disponibles.")

            st.markdown("### Evaluación técnica")
            st.caption("La evaluación observacional y la matriz documental se mantienen separadas.")
            manual_df=pd.DataFrame([{"Dimensión":x["Dimensión"],"Jugador":item["player"]["name"],"Nota":x["Nota"]} for item in (a,b) for x in item["manual"]])
            if manual_df["Nota"].notna().any():
                st.dataframe(manual_df.pivot_table(index="Dimensión",columns="Jugador",values="Nota",aggfunc="first").reset_index(),use_container_width=True,hide_index=True)
                st.plotly_chart(px.bar(manual_df.dropna(subset=["Nota"]),x="Dimensión",y="Nota",color="Jugador",barmode="group",range_y=[0,10],text_auto=".1f",template="plotly_dark",title="Valoraciones técnicas observacionales"),use_container_width=True)
            else:
                st.info("No hay evaluaciones técnicas observacionales guardadas todavía.")
            st.markdown("#### Valoración global observacional")
            global_rows=[]
            for item in (a,b):
                latest=item["latest"]
                overall=number(latest.get("overall"))
                if overall is None and latest and all(latest.get(k) is not None for k in CATEGORY_FIELDS):
                    overall=calculate_overall({k:latest[k] for k in CATEGORY_FIELDS})
                global_rows.append({"Jugador":item["player"]["name"],"Valoración global":overall,"Analista":latest.get("evaluator") or "—","Contexto":latest.get("context") or "—","Fecha":latest.get("created_at") or "—"})
            st.dataframe(pd.DataFrame(global_rows),use_container_width=True,hide_index=True)

            st.markdown("### Informe de scouting")
            report_sections=[
                ("Resumen técnico","technical_summary"),("Resumen táctico","tactical_summary"),
                ("Resumen físico","physical_summary"),("Toma de decisiones","decision_summary"),
                ("Resumen de evidencia","evidence_summary"),("Fortalezas","strengths"),
                ("Prioridades de desarrollo","development_priorities"),("Limitaciones de datos","data_limitations"),
            ]
            report_rows=[{"Apartado":title,pa["name"]:text_value(a["report"].get(key)),pb["name"]:text_value(b["report"].get(key))} for title,key in report_sections]
            st.dataframe(pd.DataFrame(report_rows),use_container_width=True,hide_index=True)
            source_cols=st.columns(2)
            for col,item in zip(source_cols,(a,b)):
                with col:
                    st.markdown(f'**Fuentes · {item["player"]["name"]}**')
                    urls=item["report"].get("source_urls") or []
                    if urls:
                        for url in urls: st.markdown(f"- [Consultar fuente]({url})")
                    else: st.caption("No hay enlaces de fuente asociados.")
            st.markdown("#### Seguimiento recomendado")
            follow=[]
            for item in (a,b):
                r=item["report"]
                follow.append({"Jugador":item["player"]["name"],"Prioridad":PRIORITY_LABELS.get(r.get("recommendation","insufficient_evidence"),"Evidencia insuficiente"),
                               "Confianza":CONFIDENCE_LABELS.get(r.get("confidence","low"),"Baja"),"Cobertura":r.get("evidence_coverage"),
                               "Fortalezas":text_value(r.get("strengths")),"Desarrollo":text_value(r.get("development_priorities"))})
            st.dataframe(pd.DataFrame(follow),use_container_width=True,hide_index=True)
            st.info("Comprueba que las temporadas, competiciones y minutos de exposición sean comparables. Los datos estadísticos, estimaciones documentales y observaciones de vídeo son capas distintas y no deben confundirse.")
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
            audit_view = {"Fecha de nacimiento": audit.get("date_of_birth") or "Sin verificar", "Edad a fecha de corte": audit.get("age_at_cutoff") or "Sin verificar", "Equipo actual": audit.get("playing_team") or "Sin verificar", "Club propietario": audit.get("owning_club") or "No indicado", "Posición verificada": audit.get("verified_position") or "Sin verificar", "Pierna dominante": audit.get("preferred_foot") or "Sin verificar", "Estado de verificación": {"pending":"Pendiente","partial":"Parcial","verified":"Verificado","conflict":"En conflicto"}.get(audit.get("verification_status"),"Pendiente"), "Confianza": CONFIDENCE_LABELS.get(audit.get("confidence"),"Baja"), "Discrepancias": audit.get("discrepancies") or [], "Notas": audit.get("notes") or "—"}
            st.dataframe(pd.DataFrame([audit_view]), use_container_width=True, hide_index=True)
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
            st.dataframe(pd.DataFrame(selected_stats).rename(columns={"season":"Temporada","competition":"Competición","team":"Equipo","appearances":"Partidos","starts":"Titularidades","minutes":"Minutos","goals":"Goles","assists":"Asistencias","saves":"Paradas","clean_sheets":"Porterías a cero","provider":"Proveedor","source_url":"Fuente","sample_scope":"Ámbito de muestra"}), use_container_width=True, hide_index=True)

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
        st.dataframe(pd.DataFrame(matches).rename(columns={"match_date":"Fecha","opponent":"Rival","competition":"Competición","own_team":"Equipo observado","result":"Resultado","phase":"Fase de juego","notes":"Observaciones","created_at":"Fecha de registro","id":"ID"}), use_container_width=True, hide_index=True)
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
    st.download_button("Descargar informes de scouting (CSV)", data=export_player_scouting_reports_csv(), file_name="football_scouting_reports.csv", mime="text/csv")
    st.caption(f"Almacenamiento activo: {get_storage_backend()}. Para una copia completa, descarga todos los CSV antes de migrar.")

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



st.markdown('<div class="scout-footer">Scouting Intelligence · Recruitment & Performance · Espacio privado · Datos actualizados a 16 dic 2026</div>', unsafe_allow_html=True)
