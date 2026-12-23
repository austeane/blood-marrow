#!/bin/sh
# Installs Marrow: the program into ~/.local/bin, and the skill for each agent that is set up here.
#   sh install.sh [--version 0.1.0] [--bin DIR] [--no-skill]
# Nothing needs root, and no shell settings are changed.
set -eu
repo=${MARROW_REPO:-austeane/blood-marrow}
version='' bin=$HOME/.local/bin skill=yes

say() { printf '%s\n' "$*"; }
die() { printf 'marrow install: %s\n' "$*" >&2; exit 1; }
get() { curl -fsSL --proto '=https' --tlsv1.2 --retry 3 -o "$2" "$1" || die "could not download $1"; }

while [ $# -gt 0 ]; do
  case $1 in
    --version) version=${2:?}; shift 2 ;;
    --bin) bin=${2:?}; shift 2 ;;
    --no-skill) skill=no; shift ;;
    -h|--help) say 'usage: sh install.sh [--version 0.1.0] [--bin DIR] [--no-skill]'; exit 0 ;;
    *) die "unknown option $1" ;;
  esac
done

# Other tools are called marrow too. Only an earlier version of this one is replaced.
ours() { "$1" --help 2> /dev/null < /dev/null | grep -q '^Finds past sessions'; }
if [ -e "$bin/marrow" ] && ! ours "$bin/marrow"; then
  die "$bin/marrow is a different program. Nothing was changed. Choose another folder with --bin DIR"
fi

case "$(uname -sm)" in
  'Darwin arm64') name=macos-arm64 ;;
  'Linux x86_64') name=linux-x86_64 ;;
  'Linux aarch64'|'Linux arm64') name=linux-arm64 ;;
  *) die "there is no ready-made program for $(uname -sm); the README says how to build it" ;;
esac
if [ "$name" = macos-arm64 ] && [ "$(sw_vers -productVersion | cut -d. -f1)" -lt 15 ]; then die 'macOS 15 or later is needed'; fi

if [ -z "$version" ]; then
  # The page of the latest release sends you on to its tag.
  version=$(curl -fsSLI --proto '=https' -o /dev/null -w '%{url_effective}' "https://github.com/$repo/releases/latest") || die 'could not find the latest release'
  version=${version##*/v}
fi
case $version in *[!0-9.]*|'') die "that is not a version: $version" ;; esac

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
file=marrow-$version-$name.tar.gz
at=https://github.com/$repo/releases/download/v$version
get "$at/$file" "$tmp/$file"
get "$at/SHA256SUMS.txt" "$tmp/sums"
want=$(grep " $file\$" "$tmp/sums" | cut -d' ' -f1) || die "SHA256SUMS.txt does not name $file"
if command -v sha256sum > /dev/null; then got=$(sha256sum "$tmp/$file"); else got=$(shasum -a 256 "$tmp/$file"); fi
[ "$want" = "${got%% *}" ] || die 'the download does not match its checksum'
tar -xzf "$tmp/$file" -C "$tmp"
from=$tmp/marrow-$version-$name

mkdir -p "$bin"
# A new file and a rename, so that a running marrow is not disturbed.
cp "$from/marrow" "$bin/.marrow.new"
chmod 755 "$bin/.marrow.new"
mv -f "$bin/.marrow.new" "$bin/marrow"
say "installed $("$bin/marrow" --version) as $bin/marrow"

put_skill() {
  if [ -L "$1/marrow" ]; then say "left $1/marrow as it is: it is a link"; return; fi
  mkdir -p "$1/marrow"
  cp "$from/skills/marrow/SKILL.md" "$1/marrow/SKILL.md"
  say "installed the skill as $1/marrow"
}
if [ "$skill" = yes ]; then
  claude=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
  if [ -d "$claude" ]; then put_skill "$claude/skills"; fi
  if [ -d "${CODEX_HOME:-$HOME/.codex}" ]; then put_skill "$HOME/.agents/skills"; fi
fi

first=$(command -v marrow || true)
if [ -n "$first" ] && [ "$first" != "$bin/marrow" ] && ! ours "$first"; then say "a different marrow comes first on your PATH: $first"; fi
case ":$PATH:" in *":$bin:"*) ;; *) say "add $bin to your PATH to run it as: marrow" ;; esac
say 'try: marrow list'
