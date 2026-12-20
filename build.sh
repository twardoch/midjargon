#!/usr/bin/env bash
# this_file: build.sh
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

uvx ruff check src tests examples
uvx ruff format --check src tests examples
uv run --isolated --refresh-package midjargon --no-project --python "${UV_PYTHON:-3.12}" --with-editable '.[test]' python -m pytest --cov=midjargon --cov-report=term-missing --cov-report=xml
uv build
