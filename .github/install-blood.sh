#!/bin/sh
# Installs the version of Blood that Marrow is written for, checked against a pinned SHA-256, for CI.
set -eu
version=0.0.19
case "$(uname -sm)" in
  "Darwin arm64") host=macos-arm64 sum=7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128 ;;
  "Linux x86_64") host=linux-x86_64 sum=1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8 ;;
  "Linux aarch64") host=linux-arm64 sum=248d179c4d42c238a05ab8508b5de2c9ee32782290532274e8056393e46d1e90 ;;
  *) echo "no Blood for $(uname -sm)" >&2; exit 1 ;;
esac
dir=${RUNNER_TEMP:?}/blood
mkdir "$dir"
curl -fsSL --retry 3 -o "$dir.tar.gz" "https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-$host.tar.gz"
echo "$sum  $dir.tar.gz" | shasum -a 256 -c -
tar -xzf "$dir.tar.gz" -C "$dir"
echo "$dir" >> "${GITHUB_PATH:?}"
"$dir/blood" --version
