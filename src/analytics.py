"""Pure functions that turn stored records into comparable scouting metrics.

Nothing here invents data: a metric that cannot be computed is ``None``.
Percentiles compare players of the same position and are not adjusted for league strength.
"""
from src.role_profiles import POSITIONS

MIN_MINUTES = 180

METRICS = {
    "goals90": "Goles / 90",
    "assists90": "Asistencias / 90",
    "ga90": "Goles + asist. / 90",
    "min_per_app": "Minutos por partido",
    "minutes": "Minutos de liga",
    "save_pct": "% de paradas",
    "cs_pct": "% porterías a cero",
}
OUTFIELD_METRICS = ("goals90", "assists90", "ga90", "min_per_app", "minutes")
KEEPER_METRICS = ("save_pct", "cs_pct", "min_per_app", "minutes")

CONFIDENCE_LABELS = {"low": "Baja", "medium": "Media", "high": "Alta"}
PRIORITY_LABELS = {
    "priority_watch": "Prioridad alta",
    "watch": "Seguimiento",
    "monitor": "Monitorizar",
    "insufficient_evidence": "Evidencia insuficiente",
    "not_a_fit": "No encaja",
}
AUDIT_LABELS = {"pending": "Pendiente", "partial": "Parcial", "verified": "Verificado", "conflict": "En conflicto"}
SCOPE_LABELS = {"league": "Liga", "cup": "Copa", "international": "Internacional",
                "all_competitions": "Todas las competiciones", "unknown": "Sin clasificar"}
TOP_FIVE = {
    "Premier League (Inglaterra)", "Bundesliga (Alemania)", "Ligue 1 (Francia)",
    "Serie A (Italia)", "LaLiga (España)", "Primera División (España)",
}
OUTSIDE_EUROPE = {"Saudi Pro League (Arabia Saudí)"}


def position_label(code):
    return POSITIONS.get(code, {}).get("label", code or "Sin posición")


def metrics_for(position):
    return KEEPER_METRICS if position == "POR" else OUTFIELD_METRICS


def number(value):
    try:
        return None if value is None or value == "" else float(value)
    except (TypeError, ValueError):
        return None


def league_line(rows):
    """The league line with most minutes. Competitions are never merged."""
    league = [r for r in rows if r.get("sample_scope") == "league"]
    return max(league, key=lambda r: number(r.get("minutes")) or 0) if league else None


def production(position, line):
    line = line or {}
    extra = line.get("metric_set") if isinstance(line.get("metric_set"), dict) else {}
    minutes, apps = number(line.get("minutes")), number(line.get("appearances"))
    goals, assists = number(line.get("goals")), number(line.get("assists"))
    out = {"minutes": minutes, "appearances": apps, "goals": goals, "assists": assists,
           "stat_competition": line.get("competition")}
    per90 = lambda v: round(90 * v / minutes, 3) if v is not None and minutes else None
    out["goals90"], out["assists90"] = per90(goals), per90(assists)
    out["ga90"] = per90(goals + assists) if goals is not None and assists is not None else None
    out["min_per_app"] = round(minutes / apps, 1) if minutes is not None and apps else None
    save = number(extra.get("save_percentage"))
    saves, conceded = number(line.get("saves")), number(extra.get("goals_conceded"))
    if save is None and saves is not None and conceded is not None and saves + conceded:
        save = 100 * saves / (saves + conceded)
    clean = number(line.get("clean_sheets"))
    out["save_pct"] = round(save, 1) if save is not None and position == "POR" else None
    out["cs_pct"] = round(100 * clean / apps, 1) if clean is not None and apps and position == "POR" else None
    return out


def matrix_score(criteria):
    """Weighted mean (1-10) of the desk estimates, or None."""
    pairs = []
    for item in (criteria or {}).values():
        if isinstance(item, dict):
            score, weight = number(item.get("score")), number(item.get("weight"))
            if score is not None and weight:
                pairs.append((score, weight))
    total = sum(w for _, w in pairs)
    return round(sum(s * w for s, w in pairs) / total, 2) if total else None


def build_records(players, reports, stats, audits, pipeline=()):
    """One flat record per player, ready for tables and charts."""
    reports_by_id = {r["player_id"]: r for r in reports}
    audits_by_id = {a["player_id"]: a for a in audits}
    stage_by_id = {p["player_id"]: p for p in pipeline}
    lines = {}
    for row in stats:
        lines.setdefault(row["player_id"], []).append(row)
    records = []
    for player in players:
        pid = player["id"]
        report = reports_by_id.get(pid) or {}
        audit = audits_by_id.get(pid) or {}
        overall = number(player.get("overall"))
        record = dict(player)
        record.update(production(player.get("position"), league_line(lines.get(pid, []))))
        record.update(
            overall=overall if overall else None,
            report=report, audit=audit, lines=lines.get(pid, []),
            role=report.get("role") or "",
            index=number(report.get("current_level_score")),
            matrix=matrix_score(report.get("criterion_scores")),
            priority=report.get("recommendation") or "insufficient_evidence",
            confidence=report.get("confidence") or "low",
            coverage=number(report.get("evidence_coverage")) or 0,
            audit_status=audit.get("verification_status") or "pending",
            stage=(stage_by_id.get(pid) or {}).get("stage"),
            stage_note=(stage_by_id.get(pid) or {}).get("note") or "",
        )
        records.append(record)
    return records


def percentile(value, cohort):
    """Mid-rank percentile (0-100) of value within cohort."""
    if value is None or not cohort:
        return None
    below = sum(1 for v in cohort if v < value)
    equal = sum(1 for v in cohort if v == value)
    return round(100 * (below + 0.5 * equal) / len(cohort))


def percentiles(records, record):
    """{metric: (value, percentile, cohort size)} against the same position.

    Players under MIN_MINUTES neither enter the cohort nor receive a percentile.
    """
    eligible = [r for r in records if r.get("position") == record.get("position")
                and (r.get("minutes") or 0) >= MIN_MINUTES]
    ranked = (record.get("minutes") or 0) >= MIN_MINUTES
    out = {}
    for key in metrics_for(record.get("position")):
        cohort = [r[key] for r in eligible if r.get(key) is not None]
        value = record.get(key)
        pct = percentile(value, cohort) if ranked and len(cohort) >= 3 else None
        out[key] = (value, pct, len(cohort))
    return out


def similar_players(records, record, limit=5):
    """Closest profiles of the same position by production percentiles and age."""
    features = lambda r: {k: v[1] for k, v in percentiles(records, r).items() if v[1] is not None and k != "minutes"}
    base = features(record)
    if len(base) < 2:
        return []
    found = []
    for other in records:
        if other["id"] == record["id"] or other.get("position") != record.get("position"):
            continue
        theirs = features(other)
        shared = [k for k in base if k in theirs]
        if len(shared) < 2:
            continue
        gaps = [abs(base[k] - theirs[k]) for k in shared]
        if record.get("age") and other.get("age"):
            gaps.append(min(100, abs(record["age"] - other["age"]) * 100 / 7))
        found.append((round(100 - sum(gaps) / len(gaps)), other))
    found.sort(key=lambda item: (-item[0], item[1]["name"]))
    return found[:limit]


def ranking(records, key, position=None, limit=None):
    rows = [r for r in records if r.get(key) is not None and (position is None or r.get("position") == position)]
    rows.sort(key=lambda r: (-r[key], -(r.get("minutes") or 0), r["name"]))
    return rows[:limit] if limit else rows
