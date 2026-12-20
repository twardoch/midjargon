---
this_file: WORK.md
---

# Flat prompt parsing for Dimjournal

The local checkout and PyPI 2.2.5 both dropped repeated references and
misread references next to `--raw`, multi-word `--no` or an image alone.
Three regression tests reproduced the loss and now pass.

Run `uv run --isolated --no-project --python 3.12 --with-editable '.[test]' python -m pytest -q`.
The full suite went from 91 passing tests to 94. The same five failures in
`tests/test_core.py` remain. Resolve their expectations for unknown parameters,
weighted variants and typed references against `tests/integration/test_workflow.py`
before changing the public string and dictionary interfaces.
