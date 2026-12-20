# this_file: src/midjargon/core/main.py
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from midjargon.core.models import PromptVariant


def format_json_output(
    variants: list[PromptVariant], include_parsed: bool = False
) -> dict[str, Any]:
    """Format prompt variants as JSON output.

    Args:
        variants: List of prompt variants to format.
        include_parsed: Whether to include parsed data in output.

    Returns:
        Dictionary containing formatted output.
    """
    if not variants:
        return {}

    results = []
    for variant in variants:
        prompt = variant.prompt
        result: dict[str, Any] = {
            "text": prompt.text,
            "images": [img.url for img in prompt.image_prompts],
            "parameters": prompt.parameters.model_dump(mode="json", exclude_none=True),
        }
        if include_parsed:
            result["parsed"] = prompt.model_dump(mode="json", exclude_none=True)
        if len(variants) == 1 and variant.weight == 1.0:
            return result
        result["weight"] = variant.weight
        results.append(result)
    return {"variants": results}
