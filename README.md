# Marrow

Search what you and your coding agents said and did in past sessions. It's a command-line tool made for agents to use, and it reads the transcripts that Claude Code, Codex and agy (Google's Antigravity command line) already keep on your computer.

<!-- THE COMPARISON TABLE GOES HERE (it comes from someone else) -->

## What it looks like

You ask your agent, "What did we decide about webhook retries?" The agent runs:

```
$ marrow webhook retry policy payment failed backoff decided
1. 1f0c9a52 Payment webhook retries (shop, Claude, 20 Dec 08:04)
  1 you: The payment webhook fails after three tries, make the retry back off
  2 agent: I changed the webhook retry policy to exponential backoff with a cap of one hour. Payment events now retry eight times.
```

`1f0c9a52` is the session and `2` is a line in it. `marrow show 1f0c9a52 2` prints that text whole, with what came before and after.

## Install

Marrow runs on Macs with Apple silicon (macOS 15 or later), on Linux (x86-64 or arm64) and on 64-bit Windows 10 and 11. There is no version for Macs with an Intel processor.

**Let your agent do it.** Paste this into Claude Code, Codex or agy:

> Install Marrow as described in https://github.com/austeane/blood-marrow, run `marrow setup`, then use it to tell me what I worked on this week.

**Or do it yourself.** On a Mac or on Linux:

```bash
brew install austeane/tap/blood-marrow
marrow setup
```

or, without Homebrew:

```bash
curl -fsSLO https://raw.githubusercontent.com/austeane/blood-marrow/main/install.sh
less install.sh      # have a look first
sh install.sh        # also runs marrow setup
```

On Windows, in PowerShell:

```powershell
curl.exe -fsSLO https://raw.githubusercontent.com/austeane/blood-marrow/main/install.ps1
notepad install.ps1      # have a look first
```

and then:

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1      # also runs marrow setup
```

`marrow setup` adds a skill, a short text file that says when and how to search, for each agent it finds. With it, your agents use Marrow by themselves.

| | Where it goes |
|---|---|
| The program | Homebrew's folder, or `~/.local/bin` with the script |
| The skill | `~/.claude/skills/marrow` for Claude Code, `~/.agents/skills/marrow` for Codex, `~/.gemini/config/skills/marrow` for agy |
| The index | `~/.marrow` |

On Windows, `~` stands for your user folder, such as `C:\Users\sam`. The program is not signed yet, so Windows may warn about it.

The scripts download the program from this repository's releases and check it against its SHA-256 checksum.

To check that it works, run `marrow list`. It shows your sessions of the last seven days. The first run reads all your transcripts, which can take some minutes when there are many. If you or your agent stop it, the next command goes on from there. After that, each command reads only what is new.

If `~/.local/bin` is not on your `PATH`, the script says how to add it. Your agents can't run `marrow` before that is done.

The package is called `blood-marrow` because other tools are called Marrow too; the command is `marrow`. If you already have a different `marrow`, the script stops and changes nothing, and `sh install.sh --bin DIR` (`install.ps1 -Bin DIR` on Windows) puts this one somewhere else. `marrow setup` leaves another tool's skill alone.

### Update

- **Homebrew:** `brew upgrade blood-marrow`, then `marrow setup`, which brings the skill up to date.
- **The script:** fetch `install.sh` or `install.ps1` again, as above, and run it. It also runs `marrow setup`.

The index stays. After some updates the next command reads all your transcripts once more, which takes as long as the first run.

### Other ways to add the skill

If your agents' skills or plugins are managed in one of these ways, use that instead of `marrow setup`. Each adds only the skill, so install the program too. The scripts run `marrow setup` unless you give them `--no-skill` (`-NoSkill` on Windows).

- **skills.sh:** `npx skills add austeane/blood-marrow -g`
- **Claude Code plugin:** `/plugin marketplace add austeane/blood-marrow`, then `/plugin install blood-marrow@blood-marrow`
- **Codex plugin:** `codex plugin marketplace add austeane/blood-marrow`, then `codex plugin add blood-marrow@blood-marrow`
- **Any other agent that can run commands:** tell it, for example in `AGENTS.md`, "To look up earlier sessions, run `marrow help`."

## Use it

```bash
marrow webhook retry policy payment failed backoff   # find sessions; 6 to 12 words work best
marrow page wording headings tone --mine             # only what you typed
marrow docker volumes prune disk full --commands     # only commands and other tool calls
marrow show 1f0c9a52                                 # each request in a session and its answer
marrow show 1f0c9a52 cookie login                    # the same, with what fits these words first
marrow list --project shop --since 3w                # recent sessions
marrow cookie login safari --since "3 Dec"           # days as 3 Dec or 2026-12-03, or how long ago: 10d, 3w, 2m, 1y
marrow again                                         # what your agents keep looking up
marrow forget 1f0c9a52                               # what would leave the index; add --yes to take it out for good
```

`marrow help` lists everything, and `marrow help show` says more about `show`. With `--json`, a search prints JSON.

`marrow again` shows which questions about the past keep coming back, so you can write the answer down once, for example in `CLAUDE.md` or `AGENTS.md`:

```
webhook, retry, backoff: 6 sessions on 5 days, 3 Nov to 20 Dec
  1f0c9a52 41 (20 Dec) webhook retry policy payment failed
  83be07d1 12 (2 Dec) retry backoff webhook decided
```

## What it reads and what it keeps

Without any settings, Marrow looks in these folders and leaves out those that don't exist:

| Agent | Folder |
|---|---|
| Claude Code | `~/.claude/projects`, and `projects` in `$CLAUDE_CONFIG_DIR` if you set that |
| Codex | `~/.codex/sessions` and `~/.codex/archived_sessions`, and the same two in `$CODEX_HOME` if you set that |
| agy | `~/.gemini/antigravity-cli/brain` |

If your transcripts are somewhere else, or you want to tell accounts apart, list the folders in `~/.marrow/roots`. Each line has a name for the account, then `claude`, `codex` or `agy`, then the folder, with one tab between them:

```
home	claude	~/.claude/projects
work	claude	~/.claude-work/projects
home	codex	~/.codex/sessions
```

On Windows you can write folders as `C:\Users\sam\...` too; results show them with `/`. Only the folders in that file are read then. The names are yours to choose; results show them, and `--account work` searches one account. Without the file, accounts have no names.

Two more files are optional, with one name on each line:

- `~/.marrow/ignore`: other commands whose calls and results should stay out, such as another history search. Only the words they searched for are kept, for `marrow again`.
- `~/.marrow/programs`: your own programs that start Codex sessions, so that what they send isn't taken for something you typed.

It does not copy whole transcripts:

| | Kept |
|---|---|
| What you typed, and your answers to an agent's questions | whole |
| What the agent wrote, and what it asked subagents to do | whole |
| Tool calls, including the files it wrote | whole, up to 200 KB each |
| Tool results | the first and last 150 bytes, and up to three lines between them that say how it went |
| Thinking, images, and text that the agent's software added by itself | no |
| Searches of past sessions | only the words searched for, which only `marrow again` and `marrow show` print |

The text stays in the index when the transcript is deleted later. Claude Code deletes transcripts after 30 days unless you change that, so Marrow may hold the only copy. If something should not be there, such as a password you pasted, `marrow forget ID` shows what it would take out, and `marrow forget ID --yes` takes that whole session out of the index and keeps it out. The transcript and any backups of `~/.marrow` still hold it, so change the password too.

## Privacy

- Marrow makes no network connections, and its index stays on your computer. What a search prints goes to the agent that ran it, and so to the company whose model that agent uses, like everything else your agent reads.
- The index is in `~/.marrow`. Only your user account can read it (on Windows, administrators can too), and it is not encrypted. It takes up about 2 GB for one person's 50,000 transcripts. To keep it in another folder, set `MARROW_HOME` to that folder, for yourself and for your agents.
- What looks like a key or a password is replaced by `[secret]` before it is stored. That can't find every one, so treat the index as you treat the transcripts. `marrow raw` prints the original line of a transcript with nothing masked. [SECURITY.md](SECURITY.md) says more.
- To remove everything it stored, delete `~/.marrow`. The list of sessions you had it forget goes too, so if Marrow runs again, it reads those again.

## How it works

**It ranks stretches of work.** A stretch runs from one request of yours to the next: what you asked, what the agent did, and what it said at the end. A single line is too short to rank well, and a whole session can cover twenty subjects. What you typed counts most, then what the agent wrote, then commands, then their output.

**Not every word has to fit.** A stretch does better the more of your words it covers and the closer together they stand. The project, the title and the first request of a session count too, since people name those things once and then stop repeating them. That's why eight or ten words work better than two.

**It keeps the marrow.** Most of a transcript is tool output, repeated context and wrapping that nobody searches for. Marrow drops that while reading, masks what looks like a password or key, and packs the rest. The table under [What it reads and what it keeps](#what-it-reads-and-what-it-keeps) says exactly what stays.

**It's always up to date.** There is no server and no schedule. Each command first looks for transcripts that are new or have grown, and reads only the new part. New text goes into a new file, and a small catalog says which files count, so a run that is cut off leaves the index as it was.

**It uses words, not embeddings.** So there is no model to download, nothing runs in the background, and a search takes a fraction of a second. If you call a thing by a name that nobody used at the time, Marrow won't guess it. Agents get round that by trying other names.

## How it was measured

<!-- The person who makes the table: which questions, which history, which machine, which versions of the other tools and on which day, and how to repeat it on your own history. -->

## Questions

**It finds no transcripts.** It then names the folders it looked in. If yours are somewhere else, list them in `~/.marrow/roots`, along with any of the usual folders you want read too.

**It finds nothing for my words.** Try other names for the same thing. Words in quotes must appear exactly as written, so leave the quotes out if you aren't sure of the text.

**Codex says that it cannot write in `~/.marrow`.** Codex runs commands in a sandbox that, unless you change it, lets them write only in the project and in temporary folders. Marrow then searches what it read before, so it finds everything but the newest messages. If it has never run outside the sandbox, there is nothing to search yet: run `marrow index` once in your own terminal. To let Codex read the newest messages too, add this to `~/.codex/config.toml`, with your own user folder:

```toml
[sandbox_workspace_write]
writable_roots = ["/Users/sam/.marrow"]
```

**A session is missing.** `marrow index` checks everything again and names the files it could not read. A search leaves out the session that is asking, unless you add `--own`.

**What happens to the index when I update Marrow?** It stays. If a new version stores it in another way, the next command reads all your transcripts once more. For transcripts that are gone, it copies the text from the old index.

**It says that a newer version made the index.** Update Marrow. If you want to stay on the older version, `marrow index --fresh` moves that index into a folder inside `~/.marrow` and makes a new one from your transcripts. The text of transcripts that no longer exist is then only in the index that was moved, and Marrow says how many there are before you decide.

**Letters such as é come out wrong in PowerShell.** That happens when its output goes to another command or into a variable, since PowerShell then expects an older encoding. Run `[Console]::OutputEncoding = [Text.Encoding]::UTF8` first.

**Do I have to keep it up to date?** No. Each command first reads what is new. There is no server and nothing to schedule.

**Can I search copies of old transcripts?** Yes. `marrow import DIR` reads a folder that is laid out like your home folder, such as an unpacked backup.

**How do I remove it?** Run `marrow setup --remove`. If a plugin or skills.sh added the skill, remove it there. Then remove the program with `brew uninstall blood-marrow`, or delete `~/.local/bin/marrow` (`marrow.exe` on Windows) if you used the script. Then delete `~/.marrow`. Your transcripts stay as they are, but the text of those that are already gone is only in that folder.

## Build it yourself

Marrow is written in [Blood](https://github.com/anomalyco/blood) 0.0.19 and uses nothing but its standard library. Blood needs Clang 16 or later.

```bash
blood build marrow.main -o ./marrow
```

[CONTRIBUTING.md](CONTRIBUTING.md) says how to test it.

## License

[MIT](LICENSE)
