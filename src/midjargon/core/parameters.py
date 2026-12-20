#!/usr/bin/env python3
# this_file: src/midjargon/core/parameters.py
"""
Parse Midjourney prompt parameters from a raw ``--key value`` string into a dict.

All values are returned as strings (or None for flags, list[str] for multi-value
params). Numeric conversion is the responsibility of higher-level callers.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Public type aliases
# ---------------------------------------------------------------------------
ParamName = str
ParamValue = str | list[str] | None
ParamDict = dict[ParamName, ParamValue]

# ---------------------------------------------------------------------------
# Alias table: short name → canonical name
# ---------------------------------------------------------------------------
PARAMETER_ALIASES: dict[str, str] = {
    "s": "stylize",
    "c": "chaos",
    "w": "weird",
    "iw": "image_weight",
    "ar": "aspect",
    "p": "personalization",
    "v": "version",
    "q": "quality",
    "cw": "character_weight",
    "sw": "style_weight",
    "sv": "style_version",
    "r": "repeat",
    "cref": "character_reference",
    "sref": "style_reference",
}

# Parameters that take NO value (presence means True/None)
FLAG_PARAMS: frozenset[str] = frozenset(
    {"tile", "turbo", "relax", "video", "remix", "raw"}
)

# Parameters that consume ALL remaining tokens until the next ``--``
MULTI_VALUE_PARAMS: frozenset[str] = frozenset(
    {"personalization", "character_reference", "style_reference"}
)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _tokenize(param_str: str) -> list[str]:
    """Split *param_str* into tokens, honouring single- and double-quoted spans."""
    tokens: list[str] = []
    current: list[str] = []
    in_quotes = False
    quote_char = ""

    for char in param_str:
        if char in ('"', "'") and not in_quotes:
            in_quotes = True
            quote_char = char
        elif in_quotes and char == quote_char:
            in_quotes = False
            quote_char = ""
        elif char.isspace() and not in_quotes:
            if current:
                tokens.append("".join(current))
                current = []
        else:
            current.append(char)

    if current:
        tokens.append("".join(current))

    return tokens


def _group_parameters(raw: str) -> list[tuple[str, list[str]]]:
    """Group each parameter with its values, keeping repeated keys in order."""
    if raw and not raw.startswith("--"):
        raise ValueError(f"Parameter name cannot start with dash: {raw}")
    groups: list[tuple[str, list[str]]] = []
    for token in _tokenize(raw):
        if token.startswith("--"):
            groups.append((token[2:], []))
        else:
            groups[-1][1].append(token)
    return groups


def _parameter_error(name: str, expanded: str, values: list[str]) -> str | None:
    if not name:
        return "Empty parameter name"
    if (
        not values
        and expanded not in FLAG_PARAMS
        and expanded not in {"niji", "personalization"}
    ):
        return f"Missing value for parameter: {name}"
    if expanded not in MULTI_VALUE_PARAMS and expanded != "no":
        limit = 0 if expanded in FLAG_PARAMS else 1
        if len(values) > limit:
            return f"Parameter name cannot start with dash: {values[limit]}"
    return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def parse_parameters(param_str: str, *, strict: bool = True) -> ParamDict:
    """Parse a ``--key [value …]`` parameter string into a dict.

    Args:
        param_str: Raw parameter string, e.g. ``"--ar 16:9 --stylize 100"``.
        strict: Raise on malformed options. If false, skip just those options.

    Returns:
        Ordered dict mapping canonical parameter names to their values.
        Flag parameters map to ``None``; multi-value parameters map to a
        ``list[str]``; all others map to a single ``str``.

    Raises:
        ValueError: On syntax errors (missing ``--``, empty name, missing value).
    """
    if not param_str:
        return {}

    params: ParamDict = {}
    for name, values in _group_parameters(param_str.strip()):
        expanded = PARAMETER_ALIASES.get(name, name)
        if error := _parameter_error(name, expanded, values):
            if strict:
                raise ValueError(error)
            continue

        if name == "niji":
            params["version"] = f"niji {values[0]}" if values else "niji"
        elif expanded in FLAG_PARAMS:
            params[expanded] = None
        elif expanded == "personalization":
            params[expanded] = " ".join(values).split() or None
        elif expanded in {"character_reference", "style_reference"}:
            refs = params.setdefault(expanded, [])
            assert isinstance(refs, list)
            refs.extend(values)
        else:
            params[expanded] = " ".join(values)
    return params
