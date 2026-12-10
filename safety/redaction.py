import re

_SECRET_PATTERNS=(
    re.compile(r"(?i)(api[_ -]?key|password|token)\s*[:=]\s*[^\s,;]+"),
    re.compile(r"(?i)AIza[0-9A-Za-z_\-]{20,}"),
)

def redact_secrets(text):
    value=str(text or "")
    for pattern in _SECRET_PATTERNS: value=pattern.sub("[REDACTED]",value)
    return value
