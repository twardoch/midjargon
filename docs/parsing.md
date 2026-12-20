---
this_file: docs/parsing.md
---

# Parsing a prompt

Use `expand_midjargon_input` first if the input contains alternatives.
The Python parsers take one prompt at a time. The CLI handles expansion
automatically.

## Alternatives and weights

```python
from midjargon import expand_midjargon_input

assert expand_midjargon_input("a {red,{blue,black}} bird") == [
    "a red bird",
    "a blue bird",
    "a black bird",
]
assert expand_midjargon_input(r"a {red\, blue,green} bird") == [
    "a red, blue bird",
    "a green bird",
]
weighted = "paper::0.7 fabric::0.3"
assert expand_midjargon_input(weighted) == [weighted]
```

The expander preserves weighted sections within each prompt. It returns a
list of strings, so each variant can go directly into the flat parser.

## Flat dictionaries

```python
from midjargon import parse_midjargon_prompt_to_dict

row = parse_midjargon_prompt_to_dict(
    "https://example.com/kite.jpg flying --sref 123 --sref 456 "
    "--sw 200 --raw --no storm clouds"
)
assert row == {
    "text": "flying",
    "images": ["https://example.com/kite.jpg"],
    "style_reference": ["123", "456"],
    "style_weight": 200,
    "raw": None,
    "no": "storm clouds",
}
```

- Leading HTTP and HTTPS URLs populate `images`. A URL after `--sref` or
  `--cref` belongs to the corresponding reference list.
- The parser normalizes whitespace and expands aliases such as `--ar` to
  `aspect`. It converts numeric settings such as style weight to numbers.
- The flat parser keeps unknown options and skips incomplete groups.
  For example, `kite --sw --sref 001 --raw` keeps the style reference and
  flag. For strict group parsing use `midjargon.core.parameters.parse_parameters`.
- Numeric settings reject non-finite numbers such as `NaN` and `1e9999`.
  The flat parser keeps unrecognised strings. The typed model rejects
  unsupported versions such as `--v 6.9`.

## Python model

```python
from midjargon import parse_midjargon_prompt

model = parse_midjargon_prompt("a kite --ar 3:2 --stylize 100")
assert model.text == "a kite"
assert model.parameters.aspect == "3:2"
assert model.parameters.stylize == 100

prompt = "https://example.org/a.jpg kite --niji 6 --sref 001 --sref 2 --raw"
model = parse_midjargon_prompt(prompt)
assert parse_midjargon_prompt(model.to_string()) == model
```

For a JSON representation of engine fields, use the [CLI](../README.md).
The local model checks supported fields. A successful conversion does not
guarantee that a particular online model accepts every setting.

## More examples

Run `sh docs/prompts.sh` from the checkout with Midjargon installed to expand
the [sample corpus](prompts.txt). It prints one JSON array per input line.
The corpus includes historical syntax and placeholder URLs for exercising
the expander. The archived [syntax notes](specification.md) and
[Midjourney reference](midjourney-docs.md) describe earlier service behavior.
