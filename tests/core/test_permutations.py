# this_file: tests/core/test_permutations.py
"""Nested groups must retain escapes until their own expansion."""

import pytest

from midjargon.core.permutations import (
    expand_permutations,
    expand_single,
    expand_text,
    split_options,
    split_permutation_options,
)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (r"{a {b\,c,d},e}", ["a b,c", "a d", "e"]),
        (r"{\{a\,b\},c} {x,y}", ["{a,b} x", "{a,b} y", "c x", "c y"]),
        (r"{a\},b\{} {1,2}", ["a} 1", "a} 2", "b{ 1", "b{ 2"]),
        (r"{a {b\,c,{d,e}},f}", ["a b,c", "a d", "a e", "f"]),
        (r"a {red,,blue,} bird", ["a red bird", "a bird", "a blue bird", "a bird"]),
        ("{, --p} --s 75", ["--s 75", "--p --s 75"]),
        ("x {y,{z,w}", ["x {y,{z,w}"]),
        ("x } {a,b} {", ["x } a {", "x } b {"]),
        (r"x {a,b\}", ["x {a,b}"]),
        (r"\\{a,b}", [r"\\a", r"\\b"]),
        (r"a\path\,text", [r"a\path,text"]),
        ("trailing\\", ["trailing\\"]),
    ],
)
def test_expansion(text: str, expected: list[str]) -> None:
    assert expand_permutations(text) == expected
    assert expand_text(text) == expected


def test_many_groups_expand_to_completion() -> None:
    assert expand_permutations("{x}" * 120) == [" ".join(["x"] * 120)]


def test_first_group_only_expands_nested_options() -> None:
    assert expand_single("{a {b,c},d} {e,f}") == ["a b {e,f}", "a c {e,f}", "d {e,f}"]


def test_split_helpers_preserve_existing_contracts() -> None:
    assert split_options(r"a\,b, {c,d}, ") == ["a,b", "{c,d}", ""]
    assert split_permutation_options('a, "b,c", ,d') == ["a", '"b,c"', "d"]
