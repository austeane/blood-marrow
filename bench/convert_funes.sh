#!/bin/bash
# convert_funes.sh HOME INTEGRATIONS OUT : every transcript through funes's own converters, as `funes add` does.
# INTEGRATIONS is a checkout of github.com/huggingface/funes-integrations. Needs jq.
mkdir -p "$3"
find "$1/.claude/projects" -name '*.jsonl' -print0 | while IFS= read -r -d '' f; do "$2/claude/claude-plugin/funes/convert" "$f" "$3/$(basename "$f" .jsonl).funes.jsonl"; done
find "$1/.codex/sessions" -name '*.jsonl' -print0 | while IFS= read -r -d '' f; do "$2/codex/codex-plugin/plugins/funes/convert" "$f" "$3/$(basename "$f" .jsonl).funes.jsonl"; done
