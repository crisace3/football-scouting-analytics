"""La app de clubes: acceso, menú, equipos e informes, con los datos ficticios."""
from pathlib import Path

import pytest

testing = pytest.importorskip("streamlit.testing.v1")

from src.club import data  # noqa: E402
from src.club.views import PAGES  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "club_app.py")


def _app(monkeypatch, page=None):
    monkeypatch.setenv("SCOUTING_APP_PASSWORD", "clave-de-prueba")
    at = testing.AppTest.from_file(APP, default_timeout=60)
    at.session_state["club_authenticated"] = True
    if page:
        at.session_state["nav_club"] = page
    return at.run()


def test_login_is_required(monkeypatch):
    monkeypatch.setenv("SCOUTING_APP_PASSWORD", "clave-de-prueba")
    at = testing.AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception and not at.radio


@pytest.mark.parametrize("page", list(PAGES))
def test_page_renders(monkeypatch, page):
    assert not _app(monkeypatch, page).exception


def test_totals_match_matches():
    players, matches, upcoming = data.load()
    assert len(players) == 180 and len(data.teams(players)) == 9 and len(upcoming) == 9
    assert players["goles"].sum() == matches["goles"].sum()
    assert players["minutos"].sum() == matches["minutos"].sum()


def test_team_button_opens_team_and_report(monkeypatch):
    at = _app(monkeypatch)
    next(b for b in at.button if b.key == "team_3").click().run()
    assert at.radio(key="nav_club").value == "Equipos" and at.selectbox(key="club_team").value == "Cadete A"
    box = at.selectbox(key="report_team_Cadete A")
    box.set_value("J061").run()
    assert not at.exception and len(at.metric) == 5


def test_report_filters(monkeypatch):
    at = _app(monkeypatch, "Informes")
    at.selectbox(key="filter_team").set_value("Infantil A")
    at.selectbox(key="filter_position").set_value("PORTERO").run()
    assert not at.exception and len(at.dataframe[0].value) == 2
