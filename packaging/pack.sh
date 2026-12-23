#!/bin/sh
# Packs ./marrow for a release: packaging/pack.sh VERSION NAME, for example 0.1.0 macos-arm64.
set -eu
version=$1 name=$2
got=$(./marrow --version)
[ "$got" = "marrow $version" ] || { echo "the program says '$got', the tag says '$version'" >&2; exit 1; }
dir=dist/marrow-$version-$name
rm -rf "$dir"
mkdir -p "$dir"
cp marrow LICENSE README.md "$dir/"
cp -R skills "$dir/"
# The program holds parts of Blood's library and, on Linux, of musl. Their licenses come with Blood.
blood=$(dirname "$(command -v blood)")
mkdir "$dir/licenses"
cp "$blood/LICENSE" "$dir/licenses/Blood-LICENSE"
cp "$blood/THIRD-PARTY-NOTICES.md" "$blood/UNICODE-LICENSE.txt" "$dir/licenses/"
# Without the setting, a Mac adds files of its own.
COPYFILE_DISABLE=1 tar -czf "$dir.tar.gz" -C dist "marrow-$version-$name"
rm -rf "$dir"
