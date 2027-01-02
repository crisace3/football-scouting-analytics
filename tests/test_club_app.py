"""La app de clubes: cada clave lleva a su sitio y un club solo ve lo suyo."""
from pathlib import Path

import pytest

testing = pytest.importorskip("streamlit.testing.v1")

from src.club import access, data  # noqa: E402
from src.club import advice  # noqa: E402
from src.club import planner as planner_module  # noqa: E402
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
    view = getattr(views, name, None)
    if name == "squad":
        view(players, matches, upcoming, argument, {})
    elif name == "reports":
        view(players, matches, upcoming, argument)
    elif name == "home":
        view(players, matches, upcoming, {})
    elif name == "upcoming_matches":
        view(players, matches, upcoming)
    elif name == "targets_page":
        view(data.load_targets(club_id))
    elif name == "planner":
        from src.club.planner import planner

        planner(players, data.load_youth(club_id), data.load_targets(club_id))
    elif name == "picker":
        import streamlit as st

        from src.club import planner

        pool = planner.everyone(players, data.load_youth(club_id), data.load_targets(club_id))
        st.session_state.setdefault("plan", {argument["team"]: {"formation": "4-3-3", "picks": {}},
                                             "Juvenil A": {"formation": "4-3-3", "picks": argument["juvenil_a"]}})
        average = players.set_index("id")[list(data.ATTRIBUTES)].mean(axis=1)
        planner.picker(pool, average, argument["team"], "DC", ("DC1", 0))
    elif name == "comparator":
        view(players, data.load_targets(club_id))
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
    screens = [("home", None), ("upcoming_matches", None), ("pending", "Vídeo"), ("targets_page", None), ("comparator", None), ("planner", None)]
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
    buttons = [b for b in at.button if b.key.startswith("pl_")]
    assert not at.exception and len(buttons) == 20
    buttons[4].click().run()
    assert not at.exception and at.session_state["sel_Cadete A"] == buttons[4].key[3:]


def test_last_matches_newest_first():
    table = last_matches(data.load("club-ejemplo")[1], "J001")
    assert list(table["J"]) == [14, 13, 12, 11, 10, 9]


def test_report_filters():
    at = _page("club-ejemplo", "reports", "Porteros")
    at.selectbox(key="team_Porteros").set_value("Infantil A").run()
    assert not at.exception and len(at.dataframe[0].value) == 2


def test_similar_players_same_position_and_ordered():
    players = data.load("club-ejemplo")[0]
    target = data.load_targets("club-ejemplo").iloc[0]
    ours = data.similar_players(target, players)
    assert set(ours["posicion"]) == {target["posicion"]}
    assert list(ours["parecido"]) == sorted(ours["parecido"], reverse=True)
    twin = ours.iloc[0]
    assert data.similar_players(twin, players).iloc[0]["parecido"] == 100


def test_comparator_against_whole_club_and_one_team():
    at = _page("club-ejemplo", "comparator")
    for group in ("Todo el club", "Cadete B"):
        at.selectbox[1].set_value(group).run()
        assert not at.exception


def _pool():
    return planner_module.everyone(data.load("club-ejemplo")[0], data.load_youth("club-ejemplo"),
                                   data.load_targets("club-ejemplo"))


def test_planner_excludes_players_finishing_their_cycle():
    pool = _pool()
    juvenil = planner_module.eligible(pool, "Juvenil A")
    assert set(juvenil["nacimiento"].str[:4]) == {"2009", "2010", "2011", "2012"}
    assert set(planner_module.eligible(pool, "Juvenil A", False)["categoria"]) == {"Juvenil"}
    infantil = planner_module.eligible(pool, "Infantil A")
    assert {"Alevín A", "Infantil C"} <= set(infantil["equipo"]) and not infantil["equipo"].str.startswith("Cadete").any()


def test_planner_opens_with_empty_pitch():
    at = _page("club-ejemplo", "planner")
    assert not at.exception and len([b for b in at.button if b.key.startswith("free_")]) == 33


def test_player_in_one_team_is_locked_in_the_others():
    cadet = planner_module.eligible(_pool(), "Juvenil B").query("equipo == 'Cadete A'").iloc[0]
    at = _page("club-ejemplo", "picker", {"team": "Juvenil B", "juvenil_a": {("DC1", 0): cadet["id"]}})
    at.button_group(key="plan_from_Juvenil B").set_value("Cadete A").run()
    button = at.button(key=f"opt_{cadet['id']}")
    assert not at.exception and button.disabled and "ya en Juvenil A" in button.label


def test_picking_a_player_and_moving_him():
    at = _page("club-ejemplo", "picker", {"team": "Juvenil B", "juvenil_a": {}})
    first = next(b for b in at.button if b.key.startswith("opt_"))
    first.click().run()
    assert not at.exception and at.session_state["plan"]["Juvenil B"]["picks"][("DC1", 0)] == first.key[4:]


def test_assign_never_leaves_a_player_twice():
    plan = {"Juvenil A": {"formation": "4-3-3", "picks": {("DC1", 0): "J001"}},
            "Juvenil B": {"formation": "4-3-3", "picks": {}}}
    planner_module.assign(plan, "Juvenil B", ("POR1", 0), "J001")
    assert planner_module.taken(plan) == {"J001": "Juvenil B"}


def test_planner_save_and_restore():
    pool = _pool()
    player = planner_module.eligible(pool, "Juvenil A").index[0]
    plan = {"Juvenil A": {"formation": "4-4-2", "picks": {("DC2", 1): player}}}
    frame = planner_module.to_frame(plan, pool)
    assert planner_module.from_frame(frame, pool, ["Juvenil A"]) == plan
    assert planner_module.from_frame(frame.assign(id="J001"), pool, ["Juvenil A"]) in ({}, {"Juvenil A": {"formation": "4-4-2", "picks": {}}})


def _suggested(club_id="club-ejemplo"):
    players = data.load(club_id)[0]
    youth = data.load_youth(club_id)
    teams = data.teams(players)
    return players, youth, advice.suggestions(players, youth, planner_module.category, teams)


def test_suggestions_are_advice_not_rules():
    players, youth, suggested = _suggested()
    current = players.set_index("id")["equipo"]
    own = {p: s for p, s in suggested.items() if p in current.index}
    # no todos los que pueden repetir repiten
    assert any(s["kind"] == "duda" for s in own.values())
    # el salto de dos escalones solo aparece como excepcional
    for player_id, s in own.items():
        name, letter = s["team"].split()
        old_name, old_letter = current[player_id].split()
        usual = min("ABC".index(old_letter) + (old_name != name), 2)
        assert s["kind"] == "excepcional" or "ABC".index(letter) >= usual - 1


def test_huge_season_allows_a_jump_from_c_to_a():
    players, youth, _ = _suggested()
    star = players[players["equipo"] == "Cadete C"].iloc[0]["id"]
    players.loc[players["id"] == star, "goles"] = 70
    suggested = advice.suggestions(players, youth, planner_module.category, data.teams(players), 14)
    assert suggested[star]["kind"] == "excepcional" and suggested[star]["team"] == "Cadete A"


def test_needs_flags_missing_position_and_weak_skill():
    players = data.load("club-ejemplo")[0]
    wingers = players[players["posicion"] == "EXTREMO"].head(1).assign(regate=2)
    gaps = advice.needs(wingers, players, data.load_targets("club-ejemplo"), ["EXTREMO", "EXTREMO"])
    assert [g["kind"] for g in gaps] == ["falta", "nivel"] and "regate" in gaps[1]["text"]


def test_planner_notes_and_coach_are_kept_per_team_and_saved():
    at = _page("club-ejemplo", "planner")
    at.text_input(key="coach_Juvenil A").input("Entrenadora Ejemplo").run()
    at.text_area(key="notes_Juvenil A").input("Falta un zurdo").run()
    at.selectbox(key="plan_team").set_value("Cadete A").run()
    assert not at.exception and at.text_area(key="notes_Cadete A").value == ""
    at.selectbox(key="plan_team").set_value("Juvenil A").run()
    assert at.text_area(key="notes_Juvenil A").value == "Falta un zurdo"
    plan = at.session_state["plan"]
    frame = planner_module.to_frame(plan, _pool())
    assert planner_module.from_frame(frame, _pool(), ["Juvenil A"])["Juvenil A"] == {"formation": "4-3-3", "picks": {}, "notes": "Falta un zurdo",
                                                                           "coach": "Entrenadora Ejemplo"}
