"""La app de clubes: cada clave lleva a su sitio y un club solo ve lo suyo."""
from pathlib import Path

import pytest

testing = pytest.importorskip("streamlit.testing.v1")

from src.club import access, data  # noqa: E402
from src.club.views import LINES, last_matches  # noqa: E402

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


def _app(monkeypatch, role):
    at = _start(monkeypatch)
    at.session_state["club_role"] = role
    return at.run()


def _view(club_id, name, argument):
    """Pinta una pantalla suelta: el menú superior no se puede pulsar desde las pruebas."""
    from src.club import data, views

    players, matches, upcoming = data.load(club_id)
    view = getattr(views, name)
    if name == "squad":
        view(players, matches, upcoming, argument, {})
    elif name == "reports":
        view(players, matches, upcoming, argument)
    elif name == "home":
        view(players, matches, upcoming, {})
    elif name == "upcoming_matches":
        view(players, matches, upcoming)
    else:
        view(argument)


def _page(club_id, name, argument=None):
    return testing.AppTest.from_function(_view, args=(club_id, name, argument), default_timeout=60).run()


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
    assert not at.exception and at.error and "club-bar\"" not in _text(at)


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
    assert not at.exception and "Panel de gestor" in _text(at)


def test_log_out(monkeypatch):
    at = _app(monkeypatch, "club-ejemplo")
    next(b for b in at.button if b.key == "logout").click().run()
    assert not at.exception and at.text_input


@pytest.mark.parametrize("club_id", ["club-ejemplo", "club-muestra"])
def test_every_screen_renders(club_id):
    screens = [("home", None), ("upcoming_matches", None), ("pending", "Scout")]
    screens += [("squad", team) for team in data.teams(data.load(club_id)[0])]
    screens += [("reports", line) for line in LINES]
    for name, argument in screens:
        assert not _page(club_id, name, argument).exception, (name, argument)


@pytest.mark.parametrize("club_id", ["club-ejemplo", "club-muestra"])
def test_totals_match_matches(club_id):
    players, matches, _ = data.load(club_id)
    assert players["goles"].sum() == matches["goles"].sum()
    assert players["minutos"].sum() == matches["minutos"].sum()


def test_squad_shows_everyone_and_a_player_card():
    at = _page("club-ejemplo", "squad", "Cadete A")
    assert not at.exception and len(at.dataframe[0].value) == 20
    assert list(at.dataframe[1].value.columns)[:2] == ["J", "Rival"]


def test_last_matches_newest_first():
    table = last_matches(data.load("club-ejemplo")[1], "J001")
    assert list(table["J"]) == [14, 13, 12, 11, 10, 9]


def test_report_filters():
    at = _page("club-ejemplo", "reports", "Porteros")
    at.selectbox(key="team_Porteros").set_value("Infantil A").run()
    assert not at.exception and len(at.dataframe[0].value) == 2
