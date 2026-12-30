"""Shared boundaries for text that may reach a person, a log-free tool or a model."""

import json
import re
from typing import Any

MAX_JSON = 512 * 1024
MAX_BRIEF = 6000
MAX_DRAFT = 24000


class InvalidInput(ValueError):
    """A problem that can be described without echoing user data."""


def _unique(items: list[tuple[str, Any]]) -> dict:
    result = dict(items)
    if len(result) != len(items):
        raise InvalidInput("Repeated JSON key. Provide each parameter once.")
    return result


def _nonfinite(_: str) -> None:
    raise InvalidInput("Use finite JSON numbers.")


def parse_json(raw: bytes) -> dict:
    if len(raw) > MAX_JSON:
        raise InvalidInput("JSON exceeds 512 KiB.")
    try:
        value = json.loads(
            raw.decode("utf-8-sig"), object_pairs_hook=_unique, parse_constant=_nonfinite
        )
    except InvalidInput:
        raise
    except (ValueError, RecursionError, UnicodeError) as exc:
        raise InvalidInput("Expected valid UTF-8 JSON.") from exc
    if not isinstance(value, dict):
        raise InvalidInput("Expected a JSON object.")
    return value


_SECRET = re.compile(
    r"(?i)(?:\bsk-(?:proj-)?[a-z0-9_-]{16,}|\b(?:ghp_|github_pat_)\w{22,}|"
    r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----|"
    r"\bauthorization\s*:\s*bearer\s+\S{8,}|\bapi[_ -]?key\s*[:=]\s*\S{12,})"
)
_INVALID = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]")


def text(value: str, name: str, maximum: int, optional: bool = False) -> str:
    if not isinstance(value, str):
        raise InvalidInput(f"{name} must be a string.")
    if len(value) > maximum:
        raise InvalidInput(f"{name} exceeds {maximum} characters.")
    if _INVALID.search(value):
        raise InvalidInput(f"{name} contains unsupported characters.")
    value = value.strip()
    if not value and not optional:
        raise InvalidInput(f"Provide a non-empty {name}.")
    if _SECRET.search(value):
        raise InvalidInput(f"Remove possible credentials from {name}.")
    return value


def choice(value: str, name: str, values: tuple[str, ...]) -> str:
    if not isinstance(value, str) or value not in values:
        raise InvalidInput(f"Choose {name} from {', '.join(values)}.")
    return value


def integer(value: int, name: str, lo: int, hi: int) -> int:
    if type(value) is not int or not lo <= value <= hi:
        raise InvalidInput(f"{name} must be an integer between {lo} and {hi}.")
    return value
