"""Lo que la app de clubes guarda en Supabase: enlaces, partes de partido y rivales vistos."""
import secrets

from src import db


def configured():
    return db.is_supabase_configured()


def client():
    return db._supabase_client()


def _table(name):
    return client().table(name)


def active_link(club_id, team):
    rows = _table("club_form_links").select("*").eq("club_id", club_id).eq("team", team).eq("active", True).execute().data
    return rows[0] if rows else None


def new_link(club_id, team):
    """Anula el enlace anterior del equipo y crea otro."""
    _table("club_form_links").update({"active": False}).eq("club_id", club_id).eq("team", team).execute()
    link = {"token": secrets.token_urlsafe(24), "club_id": club_id, "team": team,
            "pin": f"{secrets.randbelow(10000):04d}", "active": True}
    _table("club_form_links").insert(link).execute()
    return link


def find_link(token):
    rows = _table("club_form_links").select("*").eq("token", token).eq("active", True).execute().data
    return rows[0] if rows else None


def add_report(report, observed):
    saved = _table("club_match_reports").insert(report).execute().data[0]
    if observed:
        _table("club_observed_players").insert([
            {**player, "report_id": saved["id"], "club_id": report["club_id"], "team": report["team"],
             "rival": report["rival"]} for player in observed]).execute()
    return saved


def reports(club_id, status):
    return (_table("club_match_reports").select("*").eq("club_id", club_id).eq("status", status)
            .order("id").execute().data)


def set_status(club_id, report_id, status):
    # El filtro por club impide tocar partes de otro.
    _table("club_match_reports").update({"status": status}).eq("club_id", club_id).eq("id", report_id).execute()


def observed(club_id):
    """Rivales propuestos por los entrenadores, sin los de partes descartados."""
    discarded = {report["id"] for report in reports(club_id, "descartado")}
    rows = _table("club_observed_players").select("*").eq("club_id", club_id).order("id").execute().data
    return [row for row in rows if row["report_id"] not in discarded]
