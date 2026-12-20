# this_file: src/midjargon/__init__.py
"""
midjargon

A Python library for parsing and manipulating Midjourney prompts.
"""

from importlib import metadata

try:
    from midjargon.__version__ import __version__
except ImportError:
    try:
        __version__ = metadata.version("midjargon")
    except metadata.PackageNotFoundError:
        __version__ = "0.0.0"

from midjargon.core.input import expand_midjargon_input
from midjargon.core.models import (
    CharacterReference,
    ImageReference,
    MidjourneyParameters,
    MidjourneyPrompt,
    MidjourneyVersion,
    PromptVariant,
    StyleMode,
    StyleReference,
)
from midjargon.core.parser import parse_midjargon_prompt, parse_midjargon_prompt_to_dict
from midjargon.core.type_defs import (
    MidjargonDict,
    MidjargonInput,
    MidjargonList,
    MidjargonPrompt,
)
from midjargon.engines.midjourney import parse_midjourney_dict

__all__ = [
    "CharacterReference",
    "ImageReference",
    "MidjargonDict",
    "MidjargonInput",
    "MidjargonList",
    "MidjargonPrompt",
    "MidjourneyParameters",
    "MidjourneyPrompt",
    "MidjourneyVersion",
    "PromptVariant",
    "StyleMode",
    "StyleReference",
    "expand_midjargon_input",
    "parse_midjargon_prompt",
    "parse_midjargon_prompt_to_dict",
    "parse_midjourney_dict",
]
