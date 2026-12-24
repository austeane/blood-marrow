#!/bin/sh
# Installs the version of Blood that Marrow is written for, checked against a pinned SHA-256, for CI.
set -eu
version=0.0.22 pack=tar.gz bin=
case "$(uname -sm)" in
  "Darwin arm64") host=macos-arm64 sum=c25990eff1787df0a1be04a66173f5f46c32d0c9c90766ec3b28a70d6f17d5c4 ;;
  "Linux x86_64") host=linux-x86_64 sum=f2189452575967f00d754e8a9c67dc6a915f9d8e8110b65514dcf52547e20b7b ;;
  "Linux aarch64") host=linux-arm64 sum=2a40114ff137097ea3910351f8859762712af567d5d4387ccf92ed15071da468 ;;
  MINGW*" x86_64") host=windows-x86_64 pack=zip bin=/bin sum=52292dd17861f8f33edab7b8f395e52487d184c5da01c6e2392d2cb2132cfbff ;;
  *) echo "no Blood for $(uname -sm)" >&2; exit 1 ;;
esac
dir=${RUNNER_TEMP:?}/blood
mkdir "$dir"
curl -fsSL --retry 3 -o "$dir.$pack" "https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-$host.$pack"
# Windows has only the first of these.
if command -v sha256sum > /dev/null; then check=sha256sum; else check="shasum -a 256"; fi
echo "$sum  $dir.$pack" | $check -c -
# The tar that Windows has can also unpack zip files.
case $host in windows*) tar=$SYSTEMROOT/System32/tar.exe ;; *) tar=tar ;; esac
"$tar" -xf "$dir.$pack" -C "$dir"
echo "$dir$bin" >> "${GITHUB_PATH:?}"
"$dir$bin/blood" --version
