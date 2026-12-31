import re

BLOCKED = re.compile(
    r"\b(password|env|delete|inject)\b|select \* from", re.IGNORECASE)


def is_blocked(text: str) -> bool:
    return bool(BLOCKED.search(text))
