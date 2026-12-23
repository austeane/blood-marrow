#!/bin/sh
# Prints the Homebrew formula of a release: packaging/formula.sh VERSION OWNER/REPO SHA256SUMS.txt
set -eu
version=$1 repo=$2 sums=$3
sum() { grep " marrow-$version-$1.tar.gz\$" "$sums" | cut -d' ' -f1 | grep -E '^[0-9a-f]{64}$'; }
bottle() { grep " blood-marrow-$version.$1.bottle.tar.gz\$" "$sums" | cut -d' ' -f1 | grep -E '^[0-9a-f]{64}$'; }
mac=$(sum macos-arm64) x64=$(sum linux-x86_64) arm=$(sum linux-arm64)
mac_bottle=$(bottle arm64_sequoia) x64_bottle=$(bottle x86_64_linux) arm_bottle=$(bottle arm64_linux)
releases=https://github.com/$repo/releases/download/v$version
at=$releases/marrow-$version
cat <<EOF
class BloodMarrow < Formula
  desc "Search your past coding-agent sessions, made for agents to use"
  homepage "https://github.com/$repo"
  version "$version"
  license "MIT"

  bottle do
    root_url "$releases"
    sha256 cellar: :any_skip_relocation, arm64_sequoia: "$mac_bottle"
    sha256 cellar: :any_skip_relocation, arm64_linux:   "$arm_bottle"
    sha256 cellar: :any_skip_relocation, x86_64_linux:  "$x64_bottle"
  end

  on_macos do
    depends_on arch: :arm64
    depends_on macos: :sequoia
    url "$at-macos-arm64.tar.gz"
    sha256 "$mac"
  end

  on_linux do
    on_intel do
      url "$at-linux-x86_64.tar.gz"
      sha256 "$x64"
    end
    on_arm do
      url "$at-linux-arm64.tar.gz"
      sha256 "$arm"
    end
  end

  def install
    bin.install "marrow"
    pkgshare.install "skills"
  end

  def caveats
    <<~TEXT
      To teach your agents to use it, link the skill:
        mkdir -p ~/.claude/skills ~/.agents/skills
        ln -s #{opt_pkgshare}/skills/marrow ~/.claude/skills/marrow   # Claude Code
        ln -s #{opt_pkgshare}/skills/marrow ~/.agents/skills/marrow   # Codex
    TEXT
  end

  test do
    assert_equal "marrow #{version}", shell_output("#{bin}/marrow --version").strip
    folder = testpath/".claude/projects/demo"
    folder.mkpath
    (folder/"a.jsonl").write <<~JSON
      {"type":"user","sessionId":"demo-session","cwd":"/demo","timestamp":"2026-01-01T00:00:00Z","message":{"role":"user","content":"the webhook retries too fast"}}
    JSON
    assert_match "retries too fast", shell_output("#{bin}/marrow webhook retries")
  end
end
EOF
