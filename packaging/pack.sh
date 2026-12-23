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

# The same files as a ready-made Homebrew package. Without one, Homebrew acts as if it had to compile
# the program and refuses when Xcode is not the newest.
case $name in
  macos-arm64) system=arm64_sequoia ;;
  linux-x86_64) system=x86_64_linux ;;
  linux-arm64) system=arm64_linux ;;
esac
keg=dist/keg/blood-marrow/$version
rm -rf dist/keg
mkdir -p "$keg/bin" "$keg/share/blood-marrow"
mv "$dir/marrow" "$keg/bin/"
mv "$dir/skills" "$keg/share/blood-marrow/"
mv "$dir/licenses" "$dir/LICENSE" "$dir/README.md" "$keg/"
COPYFILE_DISABLE=1 tar -czf "dist/blood-marrow-$version.$system.bottle.tar.gz" -C dist/keg blood-marrow
rm -rf "$dir" dist/keg
