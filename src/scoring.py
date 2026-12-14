CATEGORY_FIELDS = {
    "technical": "Técnica",
    "tactical": "Táctica",
    "physical": "Físico",
    "mental": "Mental",
    "decision_making": "Toma de decisiones",
}

def calculate_overall(scores):
    """Calcula la media simple de las dimensiones disponibles."""
    values = [float(scores[key]) for key in CATEGORY_FIELDS if key in scores and scores[key] is not None]
    if not values:
        return 0.0
    if any(value < 1 or value > 10 for value in values):
        raise ValueError("Las puntuaciones deben estar entre 1 y 10.")
    return round(sum(values) / len(values), 2)


def calculate_weighted_score(scores):
    """Calculate a 1-10 weighted average from {criterion: {score, weight}}."""
    if not scores:
        raise ValueError("La evaluación debe contener al menos un indicador.")
    weighted_total = 0.0
    total_weight = 0.0
    for criterion, item in scores.items():
        score = float(item["score"])
        weight = float(item["weight"])
        if not 1 <= score <= 10:
            raise ValueError(f"La nota de '{criterion}' debe estar entre 1 y 10.")
        if weight <= 0:
            raise ValueError(f"El peso de '{criterion}' debe ser positivo.")
        weighted_total += score * weight
        total_weight += weight
    if total_weight <= 0:
        raise ValueError("El peso total debe ser positivo.")
    return round(weighted_total / total_weight, 2)
