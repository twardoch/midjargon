---
this_file: README.md
---

# Midjargon

Expand a Midjourney-style prompt into variations, inspect its parameters as
JSON, or convert it to a Midjourney or Fal.ai data structure. All four commands
run locally. They never submit a generation job or fetch the images you name.

## Install

Midjargon 2.3.0 requires Python 3.10 or later. To install this checkout in a
virtual environment, run these commands from the repository root.

```sh
uv venv --python 3.12
uv pip install -e '.[test]'
source .venv/bin/activate
midjargon --help
```

For the published CLI alone, use `uv tool install midjargon`. Check the
installed version with `python -c 'import midjargon; print(midjargon.__version__)'`
in the environment where you installed the library.

## Preview variations

Quote the entire prompt so your shell passes braces and spaces through.

```sh
midjargon perm 'a {red,blue} kite' --json_output
```

```json
["a red kite", "a blue kite"]
```

A prompt can consist entirely of alternatives. For example,
`midjargon perm '{one,two}' --json_output` prints `["one", "two"]`.
Prompts such as `001` and `True` also stay literal.

Each additional group multiplies the number of variants. Two colours and
three materials give six prompts. Use `\,` to keep a comma inside an option.

## Inspect a prompt

```sh
midjargon json 'a kite --ar 3:2 --sref 123 --sref 456 --raw'
```

```json
{
  "text": "a kite",
  "images": [],
  "aspect": "3:2",
  "style_reference": ["123", "456"],
  "raw": null
}
```

A flag set to `null` is present. An omitted flag has no key. Style codes stay
strings, and repeated references keep their input order.

## Choose an output format

| Command | Result with JSON output |
| --- | --- |
| `perm` | Array of expanded prompt strings, even for one variant |
| `json` | Flat dictionary with text, leading image URLs and parameters |
| `mj` | Midjourney model fields, including aspect dimensions and defaults |
| `fal` | Fal.ai mapping with `prompt` and supported parameters |

The last three commands return an object for one variant and an array for
several. `json` emits JSON by default. Add `--json_output` to the other commands
for machine-readable output. You can also use `python -m midjargon`.

```sh
midjargon mj 'a kite --ar 3:2' --json_output
midjargon fal 'a kite --ar 3:2' --json_output
```

## Use Python

```python
from midjargon import expand_midjargon_input, parse_midjargon_prompt_to_dict

variants = expand_midjargon_input("a {red,blue} kite --ar 3:2")
rows = [parse_midjargon_prompt_to_dict(prompt) for prompt in variants]
assert [row["text"] for row in rows] == ["a red kite", "a blue kite"]
assert rows[0]["aspect"] == "3:2"
```

The [parser guide](docs/parsing.md) covers image references, weighted text,
flags and conversion limits. The [runnable example](examples/basic_usage.py)
checks both the dictionary and model interfaces.

## Verify the checkout

```sh
python examples/basic_usage.py
python -m pytest -q
```

## License

[MIT](LICENSE)
