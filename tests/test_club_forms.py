import itertools
from pathlib import Path

import pytest

from src.club import data, reports, store

testing = pytest.importorskip("streamlit.testing.v1")
APP = str(Path(__file__).resolve().parents[1] / "club_app.py")


class _Query:
    def __init__(self, rows, ids):
        self.rows, self.ids, self.filters, self.action = rows, ids, {}, ("select", None)

    def select(self, *_):
        return self

    def order(self, *_):
        return self

    def eq(self, key, value):
        self.filters[key] = value
        return self

    def insert(self, value):
        self.action = ("insert", value)
        return self

    def update(self, value):
        self.action = ("update", value)
        return self

    def execute(self):
        kind, value = self.action
        if kind == "insert":
            found = [{"id": next(self.ids), "created_at": "2027-01-02T20:00:00", **v}
                     for v in (value if isinstance(value, list) else [value])]
            self.rows.extend(found)
        else:
            found = [r for r in self.rows if all(r.get(k) == v for k, v in self.filters.items())]
            if kind == "update":
                for row in found:
                    row.update(value)
        return type("Result", (), {"data": [dict(r) for r in found]})()


class FakeDatabase:
    def __init__(self):
        self.tables, self.ids = {}, itertools.count(1)

    def table(self, name):
        return _Query(self.tables.setdefault(name, []), self.ids)


@pytest.fixture
def database(monkeypatch):
    fake = FakeDatabase()
    monkeypatch.setattr(store, "configured", lambda: True)
    monkeypatch.setattr(store, "client", lambda: fake)
    return fake


def _row(player_id="", **values):
    return {"id": player_id, **{k: 0 for k in data.STATS}, **values}


def _squad():
    players = data.load("club-ejemplo")[0]
    return list(players[players["equipo"] == "Juvenil A"]["id"])


def test_validation():
    ids = _squad()
    starters = [_row(i, minutos=90) for i in ids[:11]]
    assert not reports.validate(starters, [_row()] * 10, 0)
    assert reports.validate(starters[:10] + [_row()], [], 0)
    assert reports.validate(starters, [_row(ids[0])], 0)
    assert reports.validate(starters[:10] + [_row(ids[10], minutos=90, goles=2)], [], 1)


def test_approved_report_adds_to_statistics():
    players, matches, _ = data.load("club-ejemplo")
    ids = _squad()
    starters = [_row(i, minutos=90) for i in ids[:11]]
    starters[0]["goles"] = 2
    report = {"team": "Juvenil A", "jornada": 15, "rival": "Rival", "condicion": "Fuera",
              "lineup": reports.lineup(starters, [_row(ids[11], minutos=20, amarillas=1)])}
    after, after_matches = reports.merge(players, matches, [report])
    before, after = players.set_index("id"), after.set_index("id")
    assert after.loc[ids[0], "goles"] == before.loc[ids[0], "goles"] + 2
    assert after.loc[ids[11], "minutos"] == before.loc[ids[11], "minutos"] + 20
    assert len(after_matches) == len(matches) + len(ids)
    again, again_matches = reports.merge(players, matches, [report, report])
    assert len(again_matches) == len(after_matches)


def test_links_and_reports_belong_to_one_club(database):
    first = store.new_link("club-ejemplo", "Juvenil A")
    second = store.new_link("club-ejemplo", "Juvenil A")
    assert store.find_link(first["token"]) is None and store.find_link(second["token"])
    saved = store.add_report({"club_id": "club-ejemplo", "team": "Juvenil A", "rival": "R", "status": "pendiente"},
                             [{"name": "Rival Uno"}])
    store.set_status("club-muestra", saved["id"], "aprobado")
    assert store.reports("club-ejemplo", "pendiente") and not store.observed("club-muestra")
    assert store.observed("club-ejemplo")[0]["name"] == "Rival Uno"


def _coach(database, monkeypatch, token, pin=None):
    monkeypatch.setenv("SCOUTING_APP_PASSWORD", "gestor-prueba")
    at = testing.AppTest.from_file(APP, default_timeout=90)
    at.query_params["parte"] = token
    at.run()
    if pin is not None:
        at.text_input[0].input(pin)
        at.button[0].click().run()
    return at


def test_coach_needs_valid_link_and_pin(database, monkeypatch):
    assert _coach(database, monkeypatch, "inventado").error
    link = store.new_link("club-ejemplo", "Juvenil A")
    wrong = _coach(database, monkeypatch, link["token"], "x")
    assert wrong.error and not wrong.number_input and not wrong.selectbox[1:]


def test_coach_sends_a_report(database, monkeypatch):
    link = store.new_link("club-ejemplo", "Juvenil A")
    at = _coach(database, monkeypatch, link["token"], link["pin"])
    ids = _squad()
    starters = [box for box in at.selectbox if box.label.startswith("Titular")]
    assert not at.exception and len(starters) == 11
    assert len([box for box in at.selectbox if box.label.startswith("Suplente")]) == 10
    for index, box in enumerate(starters):
        box.set_value(ids[index])
    at.text_input(key="rival_0").input("CD Rival")
    at.text_input(key="r0_name_0").input("Jugador Rival")
    next(b for b in at.button if b.label == "Enviar parte").click().run()
    assert not at.exception and at.success
    assert database.tables["club_match_reports"][0]["status"] == "pendiente"
    assert database.tables["club_observed_players"][0]["name"] == "Jugador Rival"


def _coordinator_view(page):
    from src.club import data, forms, store  # noqa: F401
    players = data.load("club-ejemplo")[0]
    if page == "send":
        forms.send_page("club-ejemplo", players)
    elif page == "inbox":
        forms.inbox_page("club-ejemplo", players)
    else:
        forms.observed_page("club-ejemplo")


def _coordinator(page):
    return testing.AppTest.from_function(_coordinator_view, args=(page,), default_timeout=90).run()


def test_coordinator_creates_link(database):
    at = _coordinator("send")
    at.button(key="create_link").click().run()
    link = store.active_link("club-ejemplo", "Juvenil A")
    assert not at.exception and link["token"] in at.code[0].value and len(link["pin"]) == 4


def test_coordinator_approves_and_sees_rivals(database):
    ids = _squad()
    store.add_report({"club_id": "club-ejemplo", "team": "Juvenil A", "jornada": 15, "rival": "CD Rival",
                      "condicion": "Fuera", "goals_for": 1, "goals_against": 0, "coach": "",
                      "lineup": reports.lineup([_row(i, minutos=90) for i in ids[:11]], []),
                      "status": "pendiente"},
                     [{"name": "Rival Uno", "position": "Extremo", "shirt": 7, "comment": ""}])
    seen = _coordinator("observed")
    assert not seen.exception and seen.dataframe[0].value["Jugador"].tolist() == ["Rival Uno"]
    at = _coordinator("inbox")
    assert not at.exception and len(at.dataframe[0].value) == 11
    next(b for b in at.button if b.label == "Aprobar").click().run()
    assert not at.exception and store.reports("club-ejemplo", "aprobado")
