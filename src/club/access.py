"""Quién entra según la clave escrita."""
from src.auth import verify_app_password

MANAGER = "gestor"


def identify(candidate, manager_code, club_codes):
    """Devuelve MANAGER, el identificador del club o None.

    Si dos clubes comparten clave no entra ninguno: no se sabe de quién es.
    """
    if verify_app_password(candidate, manager_code):
        return MANAGER
    matches = [club_id for club_id, code in club_codes.items() if verify_app_password(candidate, code)]
    return matches[0] if len(matches) == 1 else None
