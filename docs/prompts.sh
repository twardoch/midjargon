#!/bin/sh
# this_file: docs/prompts.sh
set -eu

while IFS= read -r prompt || [ -n "$prompt" ]; do
    python -m midjargon perm "$prompt" --json_output
    printf '\n'
done < "$(dirname "$0")/prompts.txt"
