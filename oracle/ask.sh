#!/bin/sh
# The duck's side of a new proof: writes our own question, with a fresh seed, bound to a site's commitments.
#   oracle/ask.sh BUNDLE PROMPT_FILE OUT     on Linux, with numpy, tokenizers and jinja2; PROMPT_FILE has one line
# BUNDLE has commitments.json and text/ of the site that will answer. OUT/asked.jsonl goes to the provider (prove.sh).
# Keep OUT and this machine: `take`, once the replies are back, holds them to what was asked here.
set -eu
bundle=$(cd "$1" && pwd) prompt=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); mkdir "$3"; out=$(cd "$3" && pwd)
[ "$(wc -l < "$prompt")" -eq 1 ] || { echo "$prompt must have one line" >&2; exit 1; }
cd "${FLASHPROVE:-third_party/FlashProve}"
python3 fp request ask "$bundle/text" "$bundle/commitments.json" "$prompt" "$out/asked.jsonl" --limit 32
