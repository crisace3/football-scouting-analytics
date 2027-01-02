"""Formulario con datos de mentira, solo para las capturas."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from src.club import forms, store, style

st.set_page_config(page_title="Parte de partido", layout="wide")
style.inject()
store.configured = lambda: True
store.find_link = lambda token: {"token": "demo", "club_id": "club-ejemplo", "team": "Juvenil A", "pin": "1234"}
forms.coach_page("demo")
