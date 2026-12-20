# this_file: tests/core/test_parser.py
"""Tests for prompt parsing functionality."""

import pytest

from midjargon.core.parser import parse_midjargon_prompt_to_dict

# Test constants
ASPECT_RATIO = "16:9"
STYLIZE_VALUE = 100
CHAOS_VALUE = 50
IMAGE_URL = "https://example.com/image.jpg"


def test_basic_prompt_parsing():
    """Test basic prompt parsing."""
    prompt = "a beautiful landscape --ar 16:9 --stylize 100"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a beautiful landscape"
    assert result["aspect"] == ASPECT_RATIO
    assert result["stylize"] == STYLIZE_VALUE


def test_prompt_with_image_url():
    """Test prompt parsing with image URL."""
    prompt = f"{IMAGE_URL} a mystical forest --chaos 50"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a mystical forest"
    assert result["images"] == [IMAGE_URL]
    assert result["chaos"] == CHAOS_VALUE


def test_prompt_with_multiple_image_urls():
    """Test prompt parsing with multiple image URLs."""
    image_urls = [
        "https://example.com/image1.jpg",
        "https://example.com/image2.jpg",
    ]
    prompt = f"{image_urls[0]} {image_urls[1]} a serene landscape --stylize 100"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a serene landscape"
    assert result["images"] == image_urls
    assert result["stylize"] == STYLIZE_VALUE


def test_prompt_with_parameters():
    """Test prompt parsing with various parameters."""
    prompt = "a futuristic city --ar 16:9 --stylize 100 --chaos 50"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a futuristic city"
    assert result["aspect"] == ASPECT_RATIO
    assert result["stylize"] == STYLIZE_VALUE
    assert result["chaos"] == CHAOS_VALUE


def test_prompt_with_empty_parameters():
    """Test prompt parsing with empty parameters."""
    prompt = "a landscape photo --tile --no blur,cars"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a landscape photo"
    assert result["tile"] is None
    assert result["no"] == "blur,cars"


def test_prompt_with_escaped_characters():
    """Test prompt parsing with escaped characters."""
    prompt = r"a \{red, blue\} bird"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == r"a \{red, blue\} bird"


def test_prompt_with_nested_permutations():
    """Test prompt parsing with nested permutations."""
    prompt = "a {big {red, blue}, small green} bird"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a {big {red, blue}, small green} bird"


def test_prompt_with_unmatched_braces():
    """Test prompt parsing with unmatched braces."""
    prompt = "a {red, blue bird"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a {red, blue bird"


def test_prompt_with_empty_permutation():
    """Test prompt parsing with empty permutation options."""
    prompt = "a {} bird"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a {} bird"


def test_prompt_with_whitespace_handling():
    """Test prompt parsing with various whitespace patterns."""
    prompt = "a {  red  ,  blue  } bird"
    result = parse_midjargon_prompt_to_dict(prompt)
    assert result["text"] == "a { red , blue } bird"


def test_repeated_references_keep_all_values_in_order() -> None:
    result = parse_midjargon_prompt_to_dict(
        f"cat --sref 001 2 --cref a --sref {IMAGE_URL} --cref b c"
    )
    assert result["style_reference"] == ["001", "2", IMAGE_URL]
    assert result["character_reference"] == ["a", "b", "c"]


def test_style_references_with_raw_and_multiword_exclusion() -> None:
    result = parse_midjargon_prompt_to_dict(
        "cat --sref 123 --raw --no green eyes --sw 150"
    )
    assert result["style_reference"] == ["123"]
    assert result["raw"] is None
    assert result["no"] == "green eyes"
    assert result["style_weight"] == 150


def test_style_references_directly_after_image() -> None:
    result = parse_midjargon_prompt_to_dict(f"{IMAGE_URL} --sref 123 --sw 100")
    assert result == {
        "images": [IMAGE_URL],
        "text": "",
        "style_reference": ["123"],
        "style_weight": 100,
    }


@pytest.mark.parametrize("broken", ["--sw", "--", "--s 1 extra", "--no", "--cref"])
def test_flat_parser_skips_only_the_incomplete_option(broken: str) -> None:
    result = parse_midjargon_prompt_to_dict(
        f'cat --tile --sref 001 {broken} --sref "a b" --raw --q 0.5'
    )
    assert result == {
        "text": "cat",
        "images": [],
        "tile": None,
        "style_reference": ["001", "a b"],
        "raw": None,
        "quality": 0.5,
    }


@pytest.mark.parametrize("value", ["NaN", "inf", "-Infinity", "1e9999"])
def test_flat_parser_rejects_nonfinite_numbers(value: str) -> None:
    with pytest.raises(ValueError, match="Invalid numeric value for style_weight"):
        parse_midjargon_prompt_to_dict(f"cat --sref 123 --sw {value}")


def test_flat_parser_preserves_nonnumeric_strings() -> None:
    assert parse_midjargon_prompt_to_dict("cat --sw custom")["style_weight"] == "custom"
