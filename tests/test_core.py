#!/usr/bin/env python3
# this_file: tests/test_core.py

import pytest

from midjargon import expand_midjargon_input
from midjargon.core.models import MidjourneyParameters, MidjourneyPrompt
from midjargon.core.parser import parse_midjargon_prompt
from midjargon.core.permutations import expand_permutations


def test_basic_prompt_parsing():
    """Test basic prompt parsing without parameters."""
    prompt = "a beautiful landscape"
    result = parse_midjargon_prompt(prompt)
    assert isinstance(result, MidjourneyPrompt)
    assert result.text == "a beautiful landscape"
    assert not result.image_prompts
    assert result.parameters == MidjourneyParameters()


def test_prompt_with_parameters():
    """Test prompt parsing with various parameters."""
    prompt = "a portrait --ar 16:9 --stylize 200 --chaos 50 --v 6"
    result = parse_midjargon_prompt(prompt)

    assert result.text == "a portrait"
    assert result.parameters.aspect == "16:9"
    assert result.parameters.stylize == 200
    assert result.parameters.chaos == 50
    assert result.parameters.version == "v6"


def test_prompt_with_image():
    """Test prompt parsing with image URLs."""
    prompt = "https://example.com/image.jpg a photo in this style"
    result = parse_midjargon_prompt(prompt)

    assert result.text == "a photo in this style"
    assert len(result.image_prompts) == 1
    assert str(result.image_prompts[0]) == "https://example.com/image.jpg"


def test_invalid_parameters() -> None:
    """The model validates known ranges and preserves unknown options."""
    with pytest.raises(ValueError, match="Invalid numeric value for chaos"):
        parse_midjargon_prompt("test --chaos 101")
    result = parse_midjargon_prompt("test --custom value")
    assert result.extra_params == {"custom": "value"}
    assert result.to_string() == "test --custom value"


def test_permutation_expansion():
    """Test permutation expansion."""
    prompt = "a {red, blue} bird on a {green, yellow} tree"
    results = expand_permutations(prompt)

    assert len(results) == 4
    assert "a red bird on a green tree" in results
    assert "a red bird on a yellow tree" in results
    assert "a blue bird on a green tree" in results
    assert "a blue bird on a yellow tree" in results


def test_escaped_permutations():
    """Test handling of escaped characters in permutations."""
    prompt = r"a {red\, orange, blue} bird"
    results = expand_permutations(prompt)

    assert len(results) == 2
    assert "a red, orange bird" in results
    assert "a blue bird" in results


def test_weighted_prompts() -> None:
    """Weights belong to one multi-prompt, preserving their original precision."""
    prompt = "first prompt::0.70 second prompt::0.3"
    assert expand_midjargon_input(prompt) == [prompt]
    assert parse_midjargon_prompt(prompt).text == prompt


def test_combined_features() -> None:
    """Each permutation retains both weighted segments."""
    prompt = "a {red, blue} bird::0.6 a {green, yellow} tree::0.4"
    results = expand_midjargon_input(prompt)
    assert len(results) == 4
    assert set(results) == {
        f"a {bird} bird::0.6 a {tree} tree::0.4"
        for bird in ("red", "blue")
        for tree in ("green", "yellow")
    }


def test_style_reference() -> None:
    """Codes and URLs retain their exact strings in the model and JSON."""
    refs = ["p123456", "00123", "https://example.com/style.jpg"]
    result = parse_midjargon_prompt("test --sref " + " ".join(refs))
    assert result.style_reference == refs
    assert result.model_dump(mode="json")["style_reference"] == refs


def test_character_reference() -> None:
    url = "https://example.com/char.jpg"
    result = parse_midjargon_prompt(f"test --cref {url} --cw 50")
    assert result.character_reference == [url]
    assert result.character_weight == 50


def test_prompt_to_string():
    """Test conversion of prompt back to string format."""
    original = "a portrait --ar 16:9 --stylize 200"
    result = parse_midjargon_prompt(original)

    # Convert back to string
    output = result.to_string()

    # Parse again to verify equivalence
    reparsed = parse_midjargon_prompt(output)
    assert reparsed.text == result.text
    assert reparsed.parameters.model_dump() == result.parameters.model_dump()
