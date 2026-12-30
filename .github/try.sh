#!/bin/sh
# Runs the built ./marrow once on a made-up transcript. `blood test` covers the rest, but not the program itself.
set -eu
home=$(mktemp -d)
mkdir -p "$home/.claude/projects/demo"
echo '{"type":"user","sessionId":"a","cwd":"/tmp/demo","timestamp":"2026-12-01T10:00:00Z","message":{"role":"user","content":"the walrus sings"}}' > "$home/.claude/projects/demo/a.jsonl"
HOME=$home MARROW_HOME=$home/index DSH_HOME=$home/.dsh ./marrow walrus | grep "you: the walrus sings"
rm -r "$home"
