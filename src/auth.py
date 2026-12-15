"""Small, constant-time password check for the private Streamlit app."""
import hmac


def verify_app_password(candidate: str, expected: str) -> bool:
    if not candidate or not expected:
        return False
    return hmac.compare_digest(candidate.encode("utf-8"), expected.encode("utf-8"))
