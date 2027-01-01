"""Every screen renders, and the main actions work, on fictional data."""
from pathlib import Path

import pytest

testing = pytest.importorskip("streamlit.testing.v1")

from src import db  # noqa: E402
from src.analytics import build_records, percentiles  # noqa: E402
from tests.demo_data import seed, seed_directory  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = ["Menú principal", "Centro de mando", "Jugadores", "Base europea", "Ficha de jugador", "Comparador", "Mapa de talento",
         "Dispersión", "Seguimiento", "Partidos", "Datos y calidad"]


@pytest.fixture
def local_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "scouting.db")
    monkeypatch.setattr(db, "is_supabase_configured", lambda: False)
    monkeypatch.setenv("SCOUTING_APP_PASSWORD", "clave-de-prueba")
    db.init_db()


def _app(page):
    at = testing.AppTest.from_file(APP, default_timeout=60)
    at.session_state["scouting_authenticated"] = True
    at.session_state["nav"] = page
    return at.run()


def _errors(at):
    return [e.value for e in at.exception]


def test_login_is_required(local_db):
    at = testing.AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception and not at.radio


@pytest.mark.parametrize("page", PAGES)
def test_page_renders_empty(local_db, page):
    assert _errors(_app(page)) == []


@pytest.mark.parametrize("page", PAGES)
def test_page_renders_with_players(local_db, page):
    seed()
    assert _errors(_app(page)) == []


def test_app_opens_on_main_menu(local_db):
    at = testing.AppTest.from_file(APP, default_timeout=60)
    at.session_state["scouting_authenticated"] = True
    at.run()
    assert _errors(at) == [] and at.radio(key="nav").value == "Menú principal" and not at.sidebar.radio
    next(b for b in at.button if b.key == "menu_2").click().run()
    assert _errors(at) == [] and at.radio(key="nav").value == "Base europea"


def test_european_directory_filters(local_db):
    seed_directory()
    at = _app("Base europea")
    assert _errors(at) == [] and len(at.dataframe[0].value) == 30
    at.selectbox(key="eu_complete").set_value("Solo fichas completas").run()
    assert _errors(at) == [] and len(at.dataframe[0].value) == 20


def test_delete_needs_confirmation(local_db):
    seed(1)
    at = _app("Ficha de jugador")
    button = next(b for b in at.button if b.label == "Eliminar jugador")
    assert button.disabled
    next(c for c in at.checkbox if c.label.startswith("Confirmo")).check().run()
    next(b for b in at.button if b.label == "Eliminar jugador").click().run()
    assert _errors(at) == [] and len(db.list_players()) == 9


def test_player_selection_changes_and_sticks(local_db):
    seed(1)
    at = _app("Ficha de jugador")
    for position in (3, 5):
        picker = next(s for s in at.selectbox if s.label == "Jugador")
        picker.select_index(position).run()
        chosen = at.session_state["player_id"]
        assert next(s for s in at.selectbox if s.label == "Jugador").value == chosen
    assert _errors(at) == [] and chosen == db.list_players()[5]["id"]


def test_add_to_pipeline_and_evaluate(local_db):
    seed(1)
    at = _app("Ficha de jugador")
    next(b for b in at.button if b.label == "Añadir a seguimiento").click().run()
    next(b for b in at.button if b.label == "Guardar evaluación técnica").click().run()
    assert _errors(at) == []
    assert len(db.list_pipeline()) == 1
    assert len(db.get_evaluations(db.list_pipeline()[0]["player_id"])) == 1


def test_dossier_pdf_handles_non_latin_names(local_db):
    from src.pdf_report import build_dossier
    seed()
    records = build_records(db.list_players(), [], db.list_all_player_season_stats(), [])
    record = next(r for r in records if "Łukasz" in r["name"])
    record["name"] += " <&> Šarić"
    pdf = build_dossier(record, percentiles(records, record), [{"criterion": "Finalización", "weight": 100, "score": 7.0}],
                        {"overall": 7, "comments": "Texto con <etiquetas> & símbolos"})
    assert pdf.startswith(b"%PDF")
