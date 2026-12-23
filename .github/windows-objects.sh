#!/bin/sh
# Compiles a Blood program to Windows object files, on any system that Blood runs on:
#   .github/windows-objects.sh ENTRY OUT_FOLDER
# Blood 0.0.19 has no Windows download. It can write the program as LLVM IR for Windows, and Clang makes
# objects of that without anything from Microsoft. Only linking them needs Windows: see link-windows.ps1.
set -eu
entry=$1 out=$2
ir=$(mktemp -d)
trap 'rm -rf "$ir"' EXIT
blood build "$entry" --emit ir --target x86_64-pc-windows-msvc -o "$ir/ir"
if grep -q '^native-src: ' "$ir/ir/MANIFEST.txt"; then echo "$entry has C sources, which this script does not compile" >&2; exit 1; fi
flags=$(sed -n 's/^cflags: //p' "$ir/ir/MANIFEST.txt")
mkdir -p "$out"
jobs=${JOBS:-$(getconf _NPROCESSORS_ONLN)}
# shellcheck disable=SC2086 # the flags are words
(cd "$ir/ir" && printf '%s\n' *.ll) | sed 's/\.ll$//' |
  xargs -P "$jobs" -I{} "${BLOOD_CC:-clang}" -c $flags "$ir/ir/{}.ll" -o "$out/{}.obj"
