# this_file: tests/core/test_roundtrip.py
"""Prompt serialization must survive a second parse."""

import json

import pytest

from midjargon import (
    MidjourneyVersion,
    PromptVariant,
    parse_midjargon_prompt,
    parse_midjargon_prompt_to_dict,
    parse_midjourney_dict,
)
from midjargon.core.main import format_json_output

IMAGES = ["https://example.org/a.jpg", "https://example.org/b.jpg"]


@pytest.mark.parametrize(
    "options",
    [
        "--s 100 --c 0 --w 0 --cw 100 --sv 2 --q 1",
        "--seed 0 --iw 0 --sw 0 --stop 10 --ar 3:2 --repeat 2",
        "--p profile1 profile2 --raw --tile --turbo",
        "--p --video --remix --relax",
        "--cref a --cref b --sref 001 --sref 02 3",
        '--sref "https://example.org/a b.jpg" --custom "two words"',
        "--no dark clouds, rain --style raw",
    ],
)
def test_prompt_round_trip(options: str) -> None:
    original = parse_midjargon_prompt(f"{' '.join(IMAGES)} kite {options}")
    rendered = original.to_string()
    assert rendered.startswith(f"{' '.join(IMAGES)} kite ")
    assert parse_midjargon_prompt(rendered) == original


@pytest.mark.parametrize("version", ["--niji", "--niji 6", "--v 5.2", "--v 6"])
def test_version_round_trip(version: str) -> None:
    text = f"kite {version}"
    assert parse_midjargon_prompt(text).to_string() == text


def test_version_enum_and_unsupported_minor() -> None:
    model = parse_midjourney_dict({"text": "kite", "version": MidjourneyVersion.NIJI6})
    assert model.to_string() == "kite --niji 6"
    assert parse_midjargon_prompt_to_dict("kite --v 6.9")["version"] == "6.9"
    with pytest.raises(ValueError, match="Invalid version"):
        parse_midjargon_prompt("kite --v 6.9")


def test_exclusions_and_flag_syntax() -> None:
    model = parse_midjargon_prompt("kite --no rain, dark clouds --raw")
    assert model.no == ["rain", "dark clouds"]
    assert model.to_string() == "kite --no rain,dark clouds --raw"


def test_variant_json_preserves_images_and_weights() -> None:
    model = parse_midjargon_prompt(f"{' '.join(IMAGES)} kite --v 6 --sref 003")
    first = PromptVariant(prompt=model)
    second = PromptVariant(prompt=model, weight=0.25)
    assert format_json_output([]) == {}
    single = format_json_output([first], include_parsed=True)
    assert single["images"] == IMAGES
    assert single["parameters"]["style_reference"] == ["003"]
    assert single["parsed"]["version"] == "v6"
    assert "weight" not in single
    multiple = format_json_output([first, second])
    assert [row["weight"] for row in multiple["variants"]] == [1, 0.25]
    assert format_json_output([second])["variants"] == multiple["variants"][1:]
    assert all(
        row["images"] == IMAGES and "parsed" not in row for row in multiple["variants"]
    )
    assert json.loads(json.dumps([single, multiple])) == [single, multiple]


@pytest.mark.parametrize("value", ["NaN", "inf", "-Infinity", "1e9999"])
def test_direct_model_conversion_rejects_nonfinite_weights(value: str) -> None:
    with pytest.raises(ValueError, match="Invalid numeric value for style_weight"):
        parse_midjourney_dict({"text": "kite", "style_weight": value})


@pytest.mark.parametrize(
    "options",
    [
        """--no "children's toys" --raw""",
        """--no "children's toys" --sref 123""",
        """--no "children's toys", '12" dolls' --raw""",
        """--p "king's" second --raw""",
        """--cref "king's" --sref '12" dolls' --raw""",
    ],
)
def test_embedded_quotes_preserve_following_parameters(options: str) -> None:
    model = parse_midjargon_prompt(f"kite {options}")
    assert parse_midjargon_prompt(model.to_string()) == model
