"""Output sanitizer preventing sensitive data leakage in QA reports."""

from __future__ import annotations

import re
from typing import Any

SENSITIVE_KEYS = {
    "password", "passwd", "pwd", "password_hash", "db_pw_preview",
    "test_password", "token", "access_token", "refresh_token",
    "authorization", "cookie", "set-cookie", "secret", "api_key", "apikey",
    "db_password", "conn_error", "connect_error",
}

SECRET_REGEXES = [
    (re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]+", re.I), r"\1[REDACTED]"),
    (re.compile(r"(\$2[aby]\$[0-9]{2}\$[./A-Za-z0-9]{10,})"), "[REDACTED_BCRYPT]"),
    (re.compile(r"(ghp_[A-Za-z0-9]{20,})"), "[REDACTED_TOKEN]"),
    (re.compile(r"(AKIA[0-9A-Z]{16})"), "[REDACTED_KEY]"),
    (re.compile(r"(?i)(password\s*[=:]\s*['\"]?)([^'\"\s,&}]+)"), r"\1[REDACTED]"),
]


def sanitize_text(value: str) -> str:
    text = value
    for pat, repl in SECRET_REGEXES:
        text = pat.sub(repl, text)
    return text


def sanitize_obj(obj: Any) -> Any:
    if isinstance(obj, dict):
        cleaned: dict[str, Any] = {}
        for k, v in obj.items():
            if str(k).lower() in SENSITIVE_KEYS:
                cleaned[k] = "[REDACTED]"
            else:
                cleaned[k] = sanitize_obj(v)
        return cleaned
    if isinstance(obj, list):
        return [sanitize_obj(item) for item in obj]
    if isinstance(obj, str):
        return sanitize_text(obj)
    return obj
