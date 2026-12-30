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
from src.role_profiles import POSITIONS, get_role_profile, get_roles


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
    return get_roles(position)[0] if position in POSITIONS else "Rol general"


def _profile_for(position, role):
    """Players registered as "Otro" (or without position) have no role matrix."""
    if position in POSITIONS:
        return get_role_profile(position, role)
    return {"description": "Sin matriz específica para esta posición.", "criteria": []}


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


def _role_metric_kind(position, criterion):
    name = str(criterion or '').casefold()
    if position == 'POR' and ('paradas' in name or 'blocajes' in name):
        return 'save_percentage'
    if position != 'POR' and any(x in name for x in ('finalización', 'finalizacion', 'remate', 'llegada al área', 'llegada al area', 'llegada y finalización')):
        return 'goals_per90'
    if position != 'POR' and any(x in name for x in ('pase decisivo', 'último pase', 'ultimo pase', 'creación de ocasiones', 'creacion de ocasiones', 'visión y último pase')):
        return 'assists_per90'
    if position != 'POR' and any(x in name for x in ('producción ofensiva', 'produccion ofensiva', 'impacto ofensivo')):
        return 'goal_involvements_per90'
    return None


def _role_metric_rows(players, stats):
    rows_by_player = {}
    for player in players:
        league_rows = [r for r in stats.get(player['id'], []) if r.get('sample_scope') == 'league']
        if not league_rows:
            continue
        row = max(league_rows, key=lambda r: int(r.get('minutes') or 0))
        minutes = int(row.get('minutes') or 0)
        if minutes < 180:
            continue
        metrics = _safe_json(row.get('metric_set'))
        values = {}
        if player.get('position') == 'POR':
            save_pct = metrics.get('save_percentage')
            faced = metrics.get('shots_on_target_faced')
            if save_pct is None and row.get('saves') is not None and metrics.get('goals_conceded') is not None:
                saves = int(row.get('saves') or 0)
                conceded = int(metrics.get('goals_conceded') or 0)
                faced = saves + conceded
                if faced:
                    save_pct = 100.0 * saves / faced
            if save_pct is not None:
                values['save_percentage'] = float(save_pct)
                values['save_sample'] = int(faced or 0)
        else:
            goals, assists = row.get('goals'), row.get('assists')
            if goals is not None:
                values['goals_per90'] = 90.0 * int(goals or 0) / minutes
            if assists is not None:
                values['assists_per90'] = 90.0 * int(assists or 0) / minutes
            if goals is not None and assists is not None:
                values['goal_involvements_per90'] = 90.0 * (int(goals or 0) + int(assists or 0)) / minutes
        rows_by_player[player['id']] = {'row': row, 'minutes': minutes, 'values': values}
    cohorts = defaultdict(list)
    for player in players:
        item = rows_by_player.get(player['id'])
        if item:
            for metric, value in item['values'].items():
                if metric != 'save_sample':
                    cohorts[(player.get('position'), metric)].append((player['id'], value))
    percentiles = {}
    for (position, metric), cohort in cohorts.items():
        ordered = sorted(cohort, key=lambda item: item[1])
        n = len(ordered)
        for rank, (player_id, _) in enumerate(ordered):
            percentiles[(player_id, metric)] = 0.5 if n == 1 else (rank + 1) / (n + 1)
    return rows_by_player, percentiles, cohorts


def _build_role_criterion_scores(player, profile, metric_item, percentiles, cohorts):
    """Build reasoned 1-10 desk estimates for every role criterion.

    Direct statistical proxies take precedence. Remaining criteria receive a
    transparent, low-confidence scouting estimate from player-specific sourced
    descriptors, role/position context, age and available competitive exposure.
    These are explicitly estimates, not observed match grades.
    """
    import re

    note = str(player.get("notes") or "").casefold()
    position = player.get("position")
    item = metric_item or {}
    row = item.get("row") or {}
    minutes = int(item.get("minutes") or 0)
    apps = int(row.get("appearances") or 0)

    positive = {
        "pace": ("veloz", "velocidad", "aceleración", "aceleracion", "zancada", "rápido", "rapido", "profundidad", "ataque al espacio"),
        "dribble": ("regate", "desborde", "1v1", "desequilibrio", "conducción", "conduccion"),
        "finish": ("goleador", "goleadora", "eficacia goleadora", "remate", "finalización", "finalizacion", "olfato goleador", "potencia de disparo"),
        "create": ("creatividad", "asociación", "asociacion", "último pase", "ultimo pase", "visión", "vision", "talento asociativo"),
        "physical": ("potencia física", "potencia fisica", "presencia física", "presencia fisica", "físico", "fisico", "dominante", "fuerza"),
        "defend": ("duelos", "recuperador", "recuperación", "recuperacion", "defensivo", "anticipación", "anticipacion", "juego aéreo", "juego aereo"),
        "versatile": ("movilidad", "polivalente", "versátil", "versatil", "recorrido", "transición", "transicion"),
        "young": ("internacional", "sub-21", "sub 21", "juvenil", "formado"),
        "keeper": ("paradas", "blocajes", "reflejos", "portero"),
    }
    negative = {
        "limited_sample": minutes < 180,
    }

    def norm(value):
        return re.sub(r"[^a-z0-9 ]", " ", str(value).casefold())

    note_norm = norm(note)
    result = {}
    for criterion in profile["criteria"]:
        name = criterion["criterion"]
        desc = norm(name + " " + criterion.get("description", ""))
        kind = _role_metric_kind(position, name)
        value = (item.get("values") or {}).get(kind) if kind else None
        pct = percentiles.get((player["id"], kind)) if kind and value is not None else None
        sample = item.get("values", {}).get("save_sample", 0) if kind == "save_percentage" else minutes
        cohort_size = len(cohorts.get((position, kind), [])) if kind else 0
        score = 5.35
        evidence = []
        matched = []
        for trait, words in positive.items():
            if any(norm(word) in note_norm for word in words):
                if ((trait == "pace" and any(w in desc for w in ("velocidad", "profundidad", "ruptura", "desmarque", "movilidad", "uno contra uno")))
                    or (trait == "dribble" and any(w in desc for w in ("conduccion", "regate", "desborde", "uno contra uno", "creatividad")))
                    or (trait == "finish" and any(w in desc for w in ("finalizacion", "remate", "gol", "area", "llegada")))
                    or (trait == "create" and any(w in desc for w in ("pase", "vision", "asociacion", "creatividad", "creacion", "progresion")))
                    or (trait == "physical" and any(w in desc for w in ("duelo", "fisic", "aereo", "potencia", "contacto", "recorrido")))
                    or (trait == "defend" and any(w in desc for w in ("defens", "duelo", "anticipacion", "recuper", "cobertura", "area")))
                    or (trait == "versatile" and any(w in desc for w in ("movilidad", "recorrido", "transicion", "apoyos", "desmarque")))
                    or (trait == "young" and any(w in desc for w in ("decision", "mental", "competitiv", "aprendizaje")))):
                    matched.append(trait)
        # Player-specific descriptor evidence is deliberately modest, not a
        # substitute for event data or match observation.
        score += min(1.25, 0.55 * len(matched))
        if position == "POR" and any(w in note_norm for w in positive["keeper"]) and any(w in desc for w in ("paradas", "blocajes", "uno contra uno")):
            score += 0.45
        if value is not None and pct is not None:
            enough_sample = sample >= 20 if kind == "save_percentage" else sample >= 180
            if enough_sample:
                reliability = min(1.0, float(sample) / (40.0 if kind == "save_percentage" else 900.0))
                statistical = 1.0 + 9.0 * pct
                score = statistical * reliability + score * (1.0 - reliability)
                evidence.append(f"Percentil {pct * 100:.1f} en {kind} dentro de la cohorte disponible.")
                status = "statistical_plus_estimate"
            else:
                status = "estimate_low_sample"
                evidence.append("La muestra estadística es demasiado reducida para una comparación fiable.")
        else:
            status = "reasoned_estimate"
        # Competitive exposure is a weak confidence modifier, never a quality
        # bonus: regular first-team minutes increase confidence only.
        if minutes < 180:
            confidence = "very_low"
            score = 5.0 + (score - 5.0) * 0.45
        elif minutes < 450:
            confidence = "low"
            score = 5.0 + (score - 5.0) * 0.65
        elif minutes < 900:
            confidence = "medium_low"
            score = 5.0 + (score - 5.0) * 0.82
        else:
            confidence = "medium"
        if matched:
            evidence.append("Descriptor individual documentado relacionado con el criterio: " + ", ".join(matched) + ".")
        else:
            evidence.append("Estimación prudente basada en posición, rol y perfil público; no existe métrica individual directa importada para este criterio.")
        if not minutes:
            evidence.append("Sin muestra de liga suficiente; se mantiene una estimación de referencia con confianza muy baja.")
        explanation = " ".join(evidence) + " Nota orientativa de escritorio, no observacional."
        result[name] = {
            "score": round(max(1.0, min(10.0, score)), 2),
            "weight": criterion["weight"],
            "status": status,
            "assessment_type": "reasoned_estimate",
            "confidence": confidence,
            "metric": kind,
            "raw_value": round(float(value), 4) if value is not None else None,
            "percentile": round(pct * 100, 1) if pct is not None else None,
            "sample": int(sample or 0),
            "cohort_size": cohort_size,
            "competition": row.get("competition"),
            "provider": row.get("provider"),
            "source_url": row.get("source_url"),
            "explanation": explanation,
        }
    return result

def generate_missing_desk_reports(force=False):
    """Create one source-traceable desk report for each current player; preserve existing reports."""
    players = list_players()
    existing = {r["player_id"]: r.get("report_version") for r in list_player_scouting_reports()}
    audits = {r["player_id"]: r for r in list_player_audits()}
    stats = defaultdict(list)
    for row in list_all_player_season_stats():
        stats[row["player_id"]].append(row)

    role_metric_items, role_percentiles, role_cohorts = _role_metric_rows(players, stats)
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
        if not force and existing.get(player_id) == "desk-scout-v15":
            continue
        audit = audits.get(player_id, {})
        stat = selected_rows.get(player_id)
        role = _choose_role(player)
        profile = _profile_for(player.get("position"), role)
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
        criterion_scores = _build_role_criterion_scores(
            player, profile, role_metric_items.get(player_id), role_percentiles, role_cohorts
        )
        pending_reports.append({
            "player_id": player_id,
            "report_version": "desk-scout-v15",
            "assessment_basis": "public_data_review",
            "report_date": "2026-12-16",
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
            "criterion_scores": criterion_scores,
        })
    upsert_player_scouting_reports_bulk(pending_reports)
    created = len(pending_reports)
    return {"created": created, "total_players": len(players), "existing_reports": sum(1 for version in existing.values() if version == "desk-scout-v15")}
