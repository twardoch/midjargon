#!/usr/bin/env python3
# this_file: src/midjargon/core/permutations.py
"""Expand nested permutation groups in Midjourney prompts."""

from __future__ import annotations

import re

# Consume paired backslashes together so the following delimiter stays active.
_TOKEN = re.compile(r"\\[\\{},]|[{},]")


def _unescape(text: str) -> str:
    """Only unescape punctuation after all group boundaries are resolved."""
    return _TOKEN.sub(lambda m: m[0] if m[0] == r"\\" else m[0][-1], text)


def _first_group(text: str) -> tuple[str, list[str], str] | None:
    """Return the first complete outer group. Keep unmatched braces literal."""
    depth = 0
    options = []
    for token in _TOKEN.finditer(text):
        if token[0] == "{":
            if depth == 0:
                opening = token.start()
                start = token.end()
            depth += 1
        elif token[0] == "}" and depth:
            depth -= 1
            if depth == 0:
                options.append(text[start : token.start()].strip())
                return text[:opening], options, text[token.end() :]
        elif token[0] == "," and depth == 1:
            options.append(text[start : token.start()].strip())
            start = token.end()
    return None


def split_options(text: str) -> list[str]:
    """Split unwrapped options, respecting nested braces and escaped commas."""
    group = _first_group("{" + text + "}")
    if not group or group[2]:
        return [_unescape(text.strip())]
    return [_unescape(option) for option in group[1]]


def _format_part(before: str, option: str, after: str) -> str:
    """Preserve word boundaries when an optional word or parameter is omitted."""
    if not option:
        before = before.removesuffix(" ")
        after = after.removeprefix(" ")
        return before + (" " if before and after else "") + after
    if before and before[-1].isalnum():
        before += " "
    if after and after[0].isalnum():
        after = " " + after
    return before + option + after


def expand_single(text: str) -> list[str]:
    """Expand only the first group, including nested groups in its options."""
    group = _first_group(text)
    if not group:
        return [text]
    before, options, after = group
    return [
        _format_part(before, variant, after)
        for option in options
        for variant in expand_permutations(option)
    ]


def expand_text(text: str) -> list[str]:
    """Expand groups in input order without reinterpreting escaped delimiters."""
    pending = [text]
    expanded = []
    while pending:
        current = pending.pop()
        group = _first_group(current)
        if not group:
            expanded.append(_unescape(current))
            continue
        before, options, after = group
        pending.extend(
            _format_part(before, option, after) for option in reversed(options)
        )
    return expanded


def expand_permutations(text: str) -> list[str]:
    """Return all variants with literal braces and commas unescaped."""
    return expand_text(text)


def split_permutation_options(text: str) -> list[str]:
    """
    Split permutation text into individual options.

    Args:
        text: Text to split.

    Returns:
        List of options.
    """
    if not text.strip():
        return [""]

    options = []
    current = []
    in_quotes = False
    pos = 0

    while pos < len(text):
        char = text[pos]
        if char == '"':
            in_quotes = not in_quotes
            current.append(char)
        elif char == "," and not in_quotes:
            options.append("".join(current).strip())
            current = []
        else:
            current.append(char)
        pos += 1

    if current:
        options.append("".join(current).strip())

    # Filter out empty options
    options = [opt for opt in options if opt]
    if not options:
        return [""]

    return options
