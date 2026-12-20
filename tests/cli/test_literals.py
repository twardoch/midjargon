# this_file: tests/cli/test_literals.py
"""Pass literal arguments through Fire, including Python-looking syntax."""

import json
import subprocess
import sys

import pytest

from midjargon import expand_midjargon_input


def run_cli(*args: str) -> str:
    return subprocess.run(
        [sys.executable, "-m", "midjargon", *args],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    ).stdout


@pytest.mark.parametrize("prompt", ["{one,two}", '{"name": "kite"}', "[1,2]", '"bird"'])
def test_perm_receives_literal_text(prompt: str) -> None:
    result = run_cli("perm", prompt, "--json_output")
    assert json.loads(result) == expand_midjargon_input(prompt)


@pytest.mark.parametrize(
    ("command", "key", "prompt"),
    [("json", "text", "123"), ("mj", "text", "True"), ("fal", "prompt", "None")],
)
def test_converter_receives_literal_text(command: str, key: str, prompt: str) -> None:
    assert json.loads(run_cli(command, prompt, "--json_output"))[key] == prompt


def test_boolean_flags_still_use_fire_parsing() -> None:
    text = run_cli("perm", "--prompt=123", "--json_output=False", "--no_color")
    assert "123" in text and "\x1b" not in text and "[" not in text
