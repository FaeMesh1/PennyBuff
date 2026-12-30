"""A single JSON tool contract for the CLI and MCP."""

from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from inspect import signature

from .compose import MODES, finish, prepare
from .library import search
from .review import AXES, PREFERENCES, blind, tally
from .scope import KINDS
from .validation import MAX_BRIEF, MAX_DRAFT, InvalidInput

FUNCTIONS: dict[str, Callable[..., dict]] = {
    "prepare": prepare,
    "finish": finish,
    "search": search,
    "blind": blind,
    "tally": tally,
}


def _object(fields: dict, required: tuple[str, ...] = ()) -> dict:
    return {
        "type": "object",
        "properties": fields,
        "required": list(required),
        "additionalProperties": False,
    }


def _string(limit: int, description: str) -> dict:
    return {"type": "string", "maxLength": limit, "description": description}


def _options(values: tuple[str, ...], description: str) -> dict:
    return {
        "type": "string",
        "enum": list(values),
        "default": values[0],
        "description": description,
    }


_BRIEF = _string(
    MAX_BRIEF, "The user's modeling request. For revisions, state the requested change."
)
_KIND = _options(KINDS, "Override scale if you know it. A village or district is a scene.")
_PREPARE = _object(
    {
        "brief": _BRIEF,
        "kind": _KIND,
        "mode": _options(
            MODES,
            "balanced supports spatial design, explore favors form, direct omits suggestions.",
        ),
        "study": _string(100, "auto, off or one matching study ID from search."),
        "palette": _string(
            100,
            "auto returns ideas outside the prompt, off skips color advice, a palette ID requests a suggestion.",
        ),
        "variation": {
            "type": "integer",
            "minimum": 0,
            "maximum": 9999,
            "default": 0,
            "description": "Rotate relevant suggestions.",
        },
        "references": {
            "type": "boolean",
            "default": False,
            "description": "Include full studies and swatches instead of compact ID matches.",
        },
        "draft": _string(
            MAX_DRAFT, "Optional existing English draft for revision. No new references are added."
        ),
        "keep": _string(MAX_BRIEF, "Details that must survive revision."),
    },
    ("brief",),
)
_REVIEW_ROW = _object(
    {
        **{k: {"type": "number", "minimum": 1, "maximum": 10, "multipleOf": 0.5} for k in AXES},
        "ready": {"type": "boolean"},
        "note": _string(1200, "Give concrete evidence."),
    },
    (*AXES, "ready", "note"),
)
_BALLOT = _object(
    {
        "packet_id": {"type": "string"},
        "rows": {"type": "object", "additionalProperties": _REVIEW_ROW},
        **{
            k: {
                "type": "string",
                "enum": ["A", "B", "C", "D", "tie"] + (["none"] if k == "pick" else []),
            }
            for k in PREFERENCES
        },
    },
    ("packet_id", "rows", *PREFERENCES),
)
_SCHEMAS = {
    "prepare": (
        "Get an English 3D writing task, optional studies, color suggestions and checks. Write the draft yourself from writer_input, then call meshbrief_finish.",
        _PREPARE,
    ),
    "finish": (
        "Check a draft. For edits repeat any keep requirements. Resolve flags and reason through checks even when flags are empty. Reply with the prompt alone.",
        _object(
            {
                "brief": _BRIEF,
                "draft": _string(MAX_DRAFT, "One completed prompt in plain text."),
                "keep": _string(
                    MAX_BRIEF, "Unchanged requirements to check again during revision."
                ),
            },
            ("brief", "draft"),
        ),
    ),
    "search": (
        "Find a design study or palette by keywords or ID. A single hex color searches nearby palettes. Keep the user's exact color.",
        _object(
            {
                "query": _string(
                    MAX_BRIEF, "English keywords, an ID or one #RGB or #RRGGBB value for palettes."
                ),
                "kind": _KIND,
                "section": _options(("studies", "palettes"), "Which library to search."),
                "limit": {"type": "integer", "minimum": 1, "maximum": 24, "default": 6},
            }
        ),
    ),
    "blind": (
        "Make an anonymous rotation of two to four final drafts. Keep key private. Give instructions and ONE packet to each independent reviewer.",
        _object(
            {
                "brief": _BRIEF,
                "drafts": {
                    "type": "object",
                    "description": "Map private names to different final texts.",
                    "minProperties": 2,
                    "maxProperties": 4,
                    "additionalProperties": _string(MAX_DRAFT, "One final prompt."),
                },
            },
            ("brief", "drafts"),
        ),
    ),
    "tally": (
        "Reveal a complete panel using its private key and one human or independent agent ballot per packet. Preserves disagreements.",
        _object(
            {
                "key": {
                    "type": "object",
                    "additionalProperties": {
                        "type": "object",
                        "additionalProperties": {"type": "string"},
                    },
                },
                "ballots": {"type": "array", "minItems": 2, "maxItems": 4, "items": _BALLOT},
            },
            ("key", "ballots"),
        ),
    ),
}


def tool_specs() -> list[dict]:
    return [
        {"name": "meshbrief_" + name, "description": description, "inputSchema": deepcopy(schema)}
        for name, (description, schema) in _SCHEMAS.items()
    ]


def call(name: str, arguments: dict) -> dict:
    """Run a registered local operation. Reject extra fields even without a validation library."""
    if not isinstance(name, str) or not isinstance(arguments, dict):
        raise InvalidInput("Expected a tool name and a JSON object.")
    name = name.removeprefix("meshbrief_")
    if name not in FUNCTIONS:
        raise InvalidInput("Unknown operation. List the tools with meshbrief tools.")
    function = FUNCTIONS[name]
    try:
        signature(function).bind(**arguments)
    except TypeError as exc:
        raise InvalidInput(f"Check the fields for {name} against meshbrief tools.") from exc
    return function(**arguments)
