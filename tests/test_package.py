# this_file: tests/test_package.py
"""Verify the documented import paths and public conversion API."""

import midjargon
from midjargon.engines import midjourney


def test_version() -> None:
    assert midjargon.__version__


def test_package_exports() -> None:
    for module in (midjargon, midjourney):
        assert not set(module.__all__).difference(vars(module))
    parsed = midjargon.parse_midjourney_dict({"text": "fern"})
    assert isinstance(parsed, midjargon.MidjourneyPrompt)
    assert parsed == midjargon.parse_midjargon_prompt("fern")


def test_converter_public_api() -> None:
    from midjargon.core.converter import (
        parse_prompt,
        permute_prompt,
        to_fal_dicts,
        to_midjourney_prompts,
    )

    assert permute_prompt("{oak,elm}") == ["oak", "elm"]
    assert parse_prompt("oak") == [{"text": "oak", "images": []}]
    assert parse_prompt("{oak,elm}", permute=False) == {
        "text": "{oak,elm}",
        "images": [],
    }
    assert to_midjourney_prompts("oak").text == "oak"
    variants = to_midjourney_prompts("{oak,elm} --ar 3:2")
    assert [(p.text, p.aspect) for p in variants] == [("oak", "3:2"), ("elm", "3:2")]
    assert to_fal_dicts({"text": "oak"}) == {"prompt": "oak"}
    assert [d["prompt"] for d in to_fal_dicts(["oak", "elm"])] == ["oak", "elm"]
