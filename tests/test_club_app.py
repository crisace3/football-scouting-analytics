"""La app de clubes: cada clave lleva a su sitio y un club solo ve lo suyo."""
from pathlib import Path

import pytest

testing = pytest.importorskip("streamlit.testing.v1")

from src.club import access, data  # noqa: E402
from src.club.views import PAGES  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "club_app.py")
CODES = {"club-ejemplo": "clave-ejemplo", "club-muestra": "clave-muestra"}


def _start(monkeypatch):
    monkeypatch.setenv("SCOUTING_APP_PASSWORD", "clave-gestor")
    at = testing.AppTest.from_file(APP, default_timeout=60)
    at.secrets["clubs"] = CODES
    return at


def _login(monkeypatch, code):
    at = _start(monkeypatch).run()
    at.text_input[0].input(code)
    at.button[0].click().run()
    return at


def _app(monkeypatch, role, page=None):
    at = _start(monkeypatch)
    at.session_state["club_role"] = role
    if page:
        at.session_state["nav_club"] = page
    return at.run()


def _text(at):
    return " ".join(str(m.value) for m in at.markdown)


def test_identify():
    assert access.identify("g", "g", CODES) == access.MANAGER
    assert access.identify("clave-muestra", "g", CODES) == "club-muestra"
    assert access.identify("otra", "g", CODES) is None
    assert access.identify("", "g", {"club-ejemplo": ""}) is None
    assert access.identify("x", "g", {"a": "x", "b": "x"}) is None


def test_wrong_code_stays_out(monkeypatch):
    at = _login(monkeypatch, "mala")
    assert not at.exception and not at.radio and at.error


def test_club_code_opens_only_its_club(monkeypatch):
    at = _login(monkeypatch, "clave-muestra")
    assert not at.exception and "Club de Muestra" in _text(at) and "Club Ejemplo" not in _text(at)
    assert [b for b in at.button if b.key.startswith("open_")] == []
    assert [b for b in at.button if b.key == "back"] == []


def test_manager_sees_all_and_can_enter_a_club(monkeypatch):
    at = _login(monkeypatch, "clave-gestor")
    assert not at.exception and len([b for b in at.button if b.key.startswith("open_")]) == 2
    next(b for b in at.button if b.key == "open_club-muestra").click().run()
    assert not at.exception and "Club de Muestra" in _text(at)
    next(b for b in at.button if b.key == "back").click().run()
    assert not at.exception and not at.radio


def test_log_out(monkeypatch):
    at = _app(monkeypatch, "club-ejemplo")
    next(b for b in at.button if b.key == "logout").click().run()
    assert not at.exception and not at.radio and at.text_input


@pytest.mark.parametrize("club_id", ["club-ejemplo", "club-muestra"])
@pytest.mark.parametrize("page", list(PAGES))
def test_page_renders(monkeypatch, club_id, page):
    assert not _app(monkeypatch, club_id, page).exception


@pytest.mark.parametrize("club_id", ["club-ejemplo", "club-muestra"])
def test_totals_match_matches(club_id):
    players, matches, _ = data.load(club_id)
    assert players["goles"].sum() == matches["goles"].sum()
    assert players["minutos"].sum() == matches["minutos"].sum()


def test_team_button_opens_team_and_report(monkeypatch):
    at = _app(monkeypatch, "club-ejemplo")
    next(b for b in at.button if b.key == "team_3").click().run()
    assert at.radio(key="nav_club").value == "Equipos" and at.selectbox(key="club_team").value == "Cadete A"
    at.selectbox(key="report_team_Cadete A").set_value("J061").run()
    assert not at.exception and len(at.metric) == 5


def test_report_filters(monkeypatch):
    at = _app(monkeypatch, "club-ejemplo", "Informes")
    at.selectbox(key="filter_team").set_value("Infantil A")
    at.selectbox(key="filter_position").set_value("PORTERO").run()
    assert not at.exception and len(at.dataframe[0].value) == 2
