# this_file: src/midjargon/core/converter.py
"""Expand and convert prompts for library and CLI callers."""

from collections.abc import Callable
from typing import TypeVar

from midjargon.core.input import expand_midjargon_input
from midjargon.core.models import MidjourneyPrompt
from midjargon.core.parser import parse_midjargon_prompt_to_dict
from midjargon.core.type_defs import MidjargonDict
from midjargon.engines.fal import FalDict, to_fal_dict
from midjargon.engines.midjourney import parse_midjourney_dict

PromptInput = str | MidjargonDict | list[str] | list[MidjargonDict]
T = TypeVar("T")


def permute_prompt(text: str) -> list[str]:
    """Expand all option groups in a prompt."""
    return expand_midjargon_input(text)


def parse_prompt(
    text: str, permute: bool = True
) -> MidjargonDict | list[MidjargonDict]:
    """Return one flat dictionary per variant, or one dictionary without expansion."""
    if not permute:
        return parse_midjargon_prompt_to_dict(text)
    return [parse_midjargon_prompt_to_dict(v) for v in permute_prompt(text)]


def _convert(prompt: PromptInput, convert: Callable[[MidjargonDict], T]) -> T | list[T]:
    """Lists stay lists. A single input expands only when it has multiple variants."""
    results = []
    for item in prompt if isinstance(prompt, list) else [prompt]:
        if isinstance(item, str):
            results.extend(
                convert(parse_midjargon_prompt_to_dict(v)) for v in permute_prompt(item)
            )
        elif isinstance(item, dict):
            results.append(convert(item))
        else:
            raise ValueError(f"Unsupported prompt type: {type(item)}")
    if not results:
        raise ValueError("No valid prompts found")
    return results if isinstance(prompt, list) or len(results) > 1 else results[0]


def to_midjourney_prompts(
    prompt: PromptInput,
) -> MidjourneyPrompt | list[MidjourneyPrompt]:
    """Validate expanded prompts using the Midjourney engine."""
    return _convert(prompt, parse_midjourney_dict)


def to_fal_dicts(prompt: PromptInput) -> FalDict | list[FalDict]:
    """Convert expanded prompts to Fal dictionaries."""
    return _convert(prompt, to_fal_dict)
