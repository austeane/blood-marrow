# Installing Marrow

The commands are in the [README](../README.md#install). This page says what they do, how to update, and how to add the skill in another way.

## What gets installed

`marrow setup` adds a skill, a short text file that says when and how to search, for each agent it finds. With it, your agents use Marrow by themselves.

| | Where it goes |
|---|---|
| The program | Homebrew's folder, or `~/.local/bin` with the script |
| The skill | `~/.claude/skills/marrow` for Claude Code, and `skills/marrow` in `$CLAUDE_CONFIG_DIR` if you set that; `~/.agents/skills/marrow` for Codex, Pi and DSH (`skills/marrow` in `$DSH_AGENTS_HOME` if set), `~/.gemini/config/skills/marrow` for agy |
| The index | `~/.marrow` |

On Windows, `~` stands for your user folder, such as `C:\Users\sam`. The program is not signed yet, so Windows may warn about it.

The scripts download the program from this repository's releases and check it against the SHA-256 checksum there, which finds a damaged download. GitHub builds the releases from the source in this repository. To check that this is true of a `.tar.gz` or `.zip` that you downloaded from there, run `gh attestation verify FILE -R austeane/blood-marrow`.

If `~/.local/bin` is not on your `PATH`, the script says how to add it. Your agents can't run `marrow` before that is done.

To check that it works, run `marrow list`. It shows your sessions of the last seven days. The first run reads all your transcripts. That took up to about a minute for 10 GB on an M4 Max, and can take several on a slower computer. If you or your agent stop it, the next command goes on from there. After that, each command reads only what is new.

The package is called `blood-marrow` because other tools are called Marrow too; the command is `marrow`. If you already have a different `marrow`, the script stops and changes nothing, and `sh install-marrow.sh --bin DIR` (`install-marrow.ps1 -Bin DIR` on Windows) puts this one somewhere else. `marrow setup` leaves another tool's skill alone.

## Update

- **Homebrew:** `brew upgrade blood-marrow`, then `marrow setup`, which brings the skill up to date.
- **The script:** fetch it again as in the README, and run it. It also runs `marrow setup`.

The index stays. After some updates the next command reads all your transcripts once more, which takes as long as the first run.

## Other ways to add the skill

If your agents' skills or plugins are managed in one of these ways, use that instead of `marrow setup`. Each adds only the skill, so install the program too. The scripts run `marrow setup` unless you give them `--no-skill` (`-NoSkill` on Windows).

- **skills.sh:** `npx skills add austeane/blood-marrow -g`
- **Claude Code plugin:** `/plugin marketplace add austeane/blood-marrow`, then `/plugin install blood-marrow@blood-marrow`
- **Codex plugin:** `codex plugin marketplace add austeane/blood-marrow`, then `codex plugin add blood-marrow@blood-marrow`
- **Any other agent that can run commands:** tell it, for example in `AGENTS.md`, "To look up earlier sessions, run `marrow help`."
