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
