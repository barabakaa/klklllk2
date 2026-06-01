from __future__ import annotations

import os


SENSITIVE_ENV_HINTS = ("TOKEN", "SECRET", "PASSWORD", "COOKIE", "BEARER")


def find_sensitive_environment_keys() -> list[str]:
    return sorted(key for key in os.environ if any(hint in key.upper() for hint in SENSITIVE_ENV_HINTS))


def redact_token(value: str | None) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "***"
    return f"{value[:4]}...{value[-4:]}"

