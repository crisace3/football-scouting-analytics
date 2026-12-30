"""Shared loading and navigation helpers for the views."""
import pandas as pd
import streamlit as st

from src import db
from src.analytics import build_records
from src.reporting import generate_missing_desk_reports

REPORT_VERSION = "desk-scout-v15"


def load():
    """Read everything once per rerun. Returns (records, pipeline_available)."""
    players = db.list_players()
    reports = db.list_player_scouting_reports()
    if len(reports) < len(players) or any(r.get("report_version") != REPORT_VERSION for r in reports):
        generate_missing_desk_reports()
        reports = db.list_player_scouting_reports()
    try:
        pipeline, available = db.list_pipeline(), True
    except Exception:  # table not created yet: the rest of the app keeps working
        pipeline, available = [], False
    records = build_records(players, reports, db.list_all_player_season_stats(), db.list_player_audits(), pipeline)
    return records, available


def open_profile(player_id):
    """Button callback: callbacks run before widgets are drawn, so they may set the menu."""
    st.session_state["player_id"] = player_id
    st.session_state["nav"] = "Ficha de jugador"


def player_label(r):
    return f'{r["name"]} · {r.get("position") or "—"} · {r.get("team") or "Sin equipo"}'


def flash(message):
    st.session_state["flash"] = message


def show_flash():
    message = st.session_state.pop("flash", None)
    if message:
        st.success(message)


def csv_button(label, frame, filename, **kwargs):
    st.download_button(label, data=pd.DataFrame(frame).to_csv(index=False).encode("utf-8-sig"),
                       file_name=filename, mime="text/csv", **kwargs)
