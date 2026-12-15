"""Evidence-led initial scouting reports.

These are desk-based reports built from the club/competition audit and sourced season
statistics. They deliberately do not invent video-only traits, physical tracking, or
psychological ratings. A missing score means the evidence is not sufficient.
"""
from collections import defaultdict

from src.db import (
    list_players, list_player_audits, list_all_player_season_stats,
    list_player_scouting_reports, upsert_player_scouting_reports_bulk,
)
from src.role_profiles import get_role_profile, get_roles


ROLE_KEYWORDS = {
    "POR": [
        (("juego de pies", "salida", "moderno", "adelantado"), "Portero adelantado"),
        ((), "Portero de área"),
    ],
    "DFC": [
        (("salida de balón", "salida limpia", "pase", "constructor", "construcción", "distribución"), "Central constructor"),
        (("duelos", "dominante", "físic", "aéreo", "potencia física"), "Central dominante"),
        ((), "Central corrector"),
    ],
    "LD": [
        (("profundidad", "ofensiv", "despliegue", "centro", "llegada", "carrilero", "recorrido", "proyección"), "Lateral profundo"),
        ((), "Lateral equilibrador"),
    ],
    "LI": [
        (("profundidad", "ofensiv", "despliegue", "centro", "llegada", "carrilero", "recorrido", "proyección"), "Lateral profundo"),
        ((), "Lateral equilibrador"),
    ],
    "MCD": [
        (("recuperación", "recuperador", "presión", "intensidad", "duelo", "sin balón", "rigor táctico"), "Pivote recuperador"),
        (("pase", "organizador", "salida", "distribución", "vertical", "progresiv", "conducción progresiva", "eje"), "Organizador de base"),
        ((), "Pivote posicional"),
    ],
    "MC": [
        (("llegada", "área", "gol", "segunda línea", "producción ofensiva"), "Interior llegador"),
        (("recorrido", "despliegue", "intensidad", "box-to-box", "potente", "romper líneas", "sin balón"), "Centrocampista box-to-box"),
        (("visión", "creativo", "entre líneas", "asociativ"), "Interior organizador"),
        ((), "Interior organizador"),
    ],
    "MP": [
        (("llegada", "gol", "finalización", "área", "goleadora", "capacidad goleadora"), "Mediapunta llegador"),
        (("visión", "creativo", "último pase", "entre líneas", "asociación", "talento asociativo", "espacios reducidos", "disparo exterior"), "Mediapunta creador"),
        ((), "Mediapunta creador"),
    ],
    "ED": [
        (("desborde", "1v1", "uno contra uno", "regate", "aceleración", "desequilibr", "velocidad", "profundidad", "conducción", "ataque al espacio", "movilidad"), "Extremo desequilibrante"),
        (("disparo", "interior", "pierna cambiada", "definición", "goleadora", "remate", "llegada al gol"), "Extremo interior"),
        (("asociación", "creatividad", "último pase", "visión"), "Extremo asociativo"),
        ((), "Extremo asociativo"),
    ],
    "EI": [
        (("desborde", "1v1", "uno contra uno", "regate", "aceleración", "desequilibr", "velocidad", "profundidad", "conducción", "ataque al espacio", "movilidad"), "Extremo desequilibrante"),
        (("disparo", "interior", "pierna cambiada", "definición", "goleadora", "remate", "llegada al gol"), "Extremo interior"),
        (("asociación", "creatividad", "último pase", "visión"), "Extremo asociativo"),
        ((), "Extremo asociativo"),
    ],
    "DC": [
        (("espaldas", "aéreo", "referencia", "potencia física", "físic", "juego aéreo", "dominante en área"), "Delantero referencia"),
        (("presión", "presionante", "intensidad"), "Delantero presionante"),
        (("movilidad", "espacio", "veloz", "desmarque", "transición", "ataque al espacio"), "Delantero móvil"),
        ((), "Delantero móvil"),
    ],
}


def _choose_role(player):
    position = player.get("position", "")
    text = " ".join(str(player.get(k) or "") for k in ("notes", "team", "competition")).casefold()
    options = ROLE_KEYWORDS.get(position, [])
    for keywords, role in options:
        if not keywords or any(word in text for word in keywords):
            return role
    return get_roles(position)[0]


def _safe_json(value):
    return value if isinstance(value, (dict, list)) else {}


def _metric_value(player, rows):
    position = player.get("position")
    league_rows = [r for r in rows if r.get("sample_scope") == "league"]
    if not league_rows:
        # Keep cup/continental-only exposure visible in the dossier, but never use it
        # as a league performance index.
        if rows:
            return None, max(rows, key=lambda r: int(r.get("minutes") or 0))
        return None, None
    # Prefer the highest-minute league row; never merge different competitions.
    row = max(league_rows, key=lambda r: int(r.get("minutes") or 0))
    minutes = int(row.get("minutes") or 0)
    apps = int(row.get("appearances") or 0)
    metrics = _safe_json(row.get("metric_set"))
    if minutes <= 0:
        return None, row
    if position == "POR":
        save_pct = metrics.get("save_percentage")
        if save_pct is not None:
            return float(save_pct), row
        saves = row.get("saves")
        conceded = metrics.get("goals_conceded")
        if saves is not None and conceded is not None and int(saves) + int(conceded) > 0:
            return 100.0 * int(saves) / (int(saves) + int(conceded)), row
        if row.get("clean_sheets") is not None and apps:
            return 100.0 * int(row["clean_sheets"]) / apps, row
        return None, row
    if row.get("goals") is None and row.get("assists") is None:
        return None, row
    goals = int(row.get("goals") or 0)
    assists = int(row.get("assists") or 0)
    return 90.0 * (goals + assists) / minutes, row


def generate_missing_desk_reports(force=False):
    """Create one source-traceable desk report for each current player; preserve existing reports."""
    players = list_players()
    existing = {r["player_id"]: r.get("report_version") for r in list_player_scouting_reports()}
    audits = {r["player_id"]: r for r in list_player_audits()}
    stats = defaultdict(list)
    for row in list_all_player_season_stats():
        stats[row["player_id"]].append(row)

    values = {}
    selected_rows = {}
    for player in players:
        metric, stat_row = _metric_value(player, stats.get(player["id"], []))
        values[player["id"]] = metric
        selected_rows[player["id"]] = stat_row

    by_position = defaultdict(list)
    for player in players:
        value = values.get(player["id"])
        if value is not None:
            by_position[player.get("position")].append((player["id"], value))
    percentiles = {}
    for position, cohort in by_position.items():
        ordered = sorted(cohort, key=lambda item: item[1])
        n = len(ordered)
        for rank, (player_id, _) in enumerate(ordered):
            percentiles[player_id] = 0.5 if n == 1 else (rank + 1) / (n + 1)

    pending_reports = []
    for player in players:
        player_id = player["id"]
        if not force and existing.get(player_id) == "desk-scout-v12":
            continue
        audit = audits.get(player_id, {})
        stat = selected_rows.get(player_id)
        role = _choose_role(player)
        profile = get_role_profile(player.get("position"), role)
        metric = values.get(player_id)
        pct = percentiles.get(player_id)
        minutes = int((stat or {}).get("minutes") or 0)
        apps = int((stat or {}).get("appearances") or 0)
        age = int(player.get("age") or 0)

        current_score = None
        recommendation = "insufficient_evidence"
        confidence = "low"
        if metric is not None and pct is not None:
            # Cohort-relative statistical output index, not a match-observation grade.
            sample_factor = min(1.0, minutes / 900.0)
            raw = 5.0 + 4.0 * pct
            current_score = round(5.0 + (raw - 5.0) * sample_factor, 2)
            confidence = "medium" if minutes >= 700 else "low"
            if minutes < 180:
                recommendation = "insufficient_evidence"
            else:
                recommendation = "priority_watch" if current_score >= 7.5 and minutes >= 700 else (
                    "watch" if current_score >= 6.5 and minutes >= 450 else "monitor"
                )
        elif stat and minutes >= 450:
            recommendation = "monitor"
            confidence = "low"

        strengths = []
        if player.get("notes"):
            note = str(player["notes"])
            # Retain only the concise player-specific football descriptor, not source boilerplate.
            descriptor = note.split("Fuentes:")[0].strip()
            if descriptor:
                strengths.append(descriptor)
        if stat and minutes:
            if player.get("position") == "POR":
                metrics = _safe_json(stat.get("metric_set"))
                if stat.get("saves") is not None:
                    strengths.append(f"{stat.get('saves')} paradas registradas en {apps} partidos.")
                if stat.get("clean_sheets") is not None:
                    strengths.append(f"{stat.get('clean_sheets')} porterías a cero en la competición.")
                if metrics.get("save_percentage") is not None:
                    strengths.append(f"{metrics['save_percentage']}% de paradas según la fuente enlazada.")
            else:
                g = int(stat.get("goals") or 0)
                a = int(stat.get("assists") or 0)
                if g or a:
                    strengths.append(f"{g} goles y {a} asistencias en {apps} partidos y {minutes} minutos.")
                else:
                    strengths.append(f"Muestra de {apps} partidos y {minutes} minutos en {stat.get('competition', 'liga')}.")
        if not strengths:
            strengths.append("Perfil inicial identificado; la evidencia pública disponible aún no permite aislar una fortaleza cuantitativa.")
        priorities = [
            f"Validar en vídeo: {criterion['criterion'].lower()}."
            for criterion in profile["criteria"][:2]
        ]
        discrepancies = audit.get("discrepancies") or []
        if isinstance(discrepancies, str):
            discrepancies = [discrepancies]
        limitations = [
            "Informe de escritorio; no equivale a observación presencial ni análisis de vídeo completo.",
            "No hay datos de tracking físico, velocidad, carga, historial médico ni evaluación psicológica.",
            "Las métricas disponibles pueden cubrir solo una competición y no están ajustadas por posesión, rival o fuerza de liga.",
        ]
        limitations.extend(str(item) for item in discrepancies)
        sources = []
        for key in ("identity_source_url", "club_source_url", "position_source_url", "foot_source_url"):
            url = audit.get(key)
            if url and url not in sources:
                sources.append(url)
        for row in stats.get(player_id, []):
            url = row.get("source_url")
            if url and url not in sources:
                sources.append(url)
        # Empty source lists are preferable to substituting a generic methodology link.

        stat_summary = {}
        if stat:
            stat_summary = {
                "season": stat.get("season"), "competition": stat.get("competition"),
                "provider": stat.get("provider"), "appearances": apps,
                "starts": stat.get("starts"), "minutes": minutes,
                "goals": stat.get("goals"), "assists": stat.get("assists"),
                "saves": stat.get("saves"), "clean_sheets": stat.get("clean_sheets"),
                "metric_set": _safe_json(stat.get("metric_set")),
                "sample_scope": stat.get("sample_scope"),
                "source_url": stat.get("source_url"),
                "cohort_percentile": round(pct * 100, 1) if pct is not None else None,
                "all_competitions": [
                    {
                        "season": line.get("season"), "competition": line.get("competition"),
                        "team": line.get("team"), "appearances": line.get("appearances"),
                        "starts": line.get("starts"), "minutes": line.get("minutes"),
                        "goals": line.get("goals"), "assists": line.get("assists"),
                        "provider": line.get("provider"), "source_url": line.get("source_url"),
                        "sample_scope": line.get("sample_scope"),
                    }
                    for line in stats.get(player_id, [])
                ],
            }
        evidence_parts = [
            f"Equipo registrado: {player.get('team') or 'pendiente'}.",
            f"Competición: {player.get('competition') or 'pendiente'}.",
            f"Auditoría de identidad: {audit.get('verification_status', 'pending')} ({audit.get('confidence', 'low')}).",
        ]
        if stat:
            evidence_parts.append(
                f"Temporada {stat.get('season')} · {stat.get('competition')}: {apps} PJ, {minutes} min; proveedor {stat.get('provider')}."
            )
        else:
            evidence_parts.append("Sin línea estadística de liga importada; se evita asignar una nota de rendimiento.")
        if audit.get("notes"):
            evidence_parts.append(str(audit["notes"]))
        role_description = profile["description"]
        technical = " ".join(strengths)
        tactical = f"Rol de trabajo propuesto: {role}. {role_description} La asignación es una hipótesis inicial que debe confirmarse con vídeo."
        physical = "No se asigna nota física sin datos de tracking o pruebas estandarizadas. Validar aceleración, velocidad máxima, potencia y capacidad de repetir esfuerzos."
        decision = "Toma de decisiones pendiente de validación mediante secuencias completas: escaneo, elección de acción, ejecución bajo presión y respuesta tras pérdida."
        pending_reports.append({
            "player_id": player_id,
            "report_version": "desk-scout-v12",
            "assessment_basis": "public_data_review",
            "report_date": "2026-12-15",
            "role": role,
            "current_level_score": current_score,
            "potential_score": None,
            "role_fit_score": None,
            "confidence": confidence,
            "evidence_coverage": min(100, (20 if audit.get("identity_source_url") else 0)
                                     + (20 if audit.get("club_source_url") else 0)
                                     + (15 if audit.get("position_source_url") else 0)
                                     + (15 if audit.get("foot_source_url") else 0)
                                     + (30 if stat else 0)),
            "recommendation": recommendation,
            "strengths": strengths,
            "development_priorities": priorities,
            "technical_summary": technical,
            "tactical_summary": tactical,
            "physical_summary": physical,
            "decision_summary": decision,
            "evidence_summary": " ".join(evidence_parts),
            "data_limitations": limitations,
            "source_urls": sources,
            "stats_snapshot": stat_summary,
            "criterion_scores": {item["criterion"]: None for item in profile["criteria"]},
        })
    upsert_player_scouting_reports_bulk(pending_reports)
    created = len(pending_reports)
    return {"created": created, "total_players": len(players), "existing_reports": sum(1 for version in existing.values() if version == "desk-scout-v12")}
