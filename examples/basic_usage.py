#!/usr/bin/env python3
# this_file: examples/basic_usage.py
"""Run the offline examples with Python after installing this checkout."""

import json

from midjargon import (
    expand_midjargon_input,
    parse_midjargon_prompt,
    parse_midjargon_prompt_to_dict,
)


def main() -> None:
    """Compare the flat parser, typed model and permutation expander."""
    source = (
        "https://example.com/kite.jpg a {red,blue} kite "
        "--sref 123 --sref 456 --sw 200 --raw --no storm clouds"
    )
    variants = expand_midjargon_input(source)
    rows = [parse_midjargon_prompt_to_dict(item) for item in variants]
    assert [row["text"] for row in rows] == ["a red kite", "a blue kite"]
    for row in rows:
        assert row["images"] == ["https://example.com/kite.jpg"]
        assert row["style_reference"] == ["123", "456"]
        assert row["style_weight"] == 200
        assert row["raw"] is None
        assert row["no"] == "storm clouds"
    print(json.dumps(rows, indent=2))

    model = parse_midjargon_prompt("a kite --ar 3:2 --stylize 100")
    assert model.parameters.aspect == "3:2"
    assert model.parameters.stylize == 100
    print(model.text, model.parameters.aspect, model.parameters.stylize)

    weighted = "paper::0.7 fabric::0.3"
    assert expand_midjargon_input(weighted) == [weighted]
    assert expand_midjargon_input(r"a {red\, blue,green} bird") == [
        "a red, blue bird",
        "a green bird",
    ]


if __name__ == "__main__":
    main()
