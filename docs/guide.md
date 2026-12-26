# Guide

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
home	codex	~/.codex/archived_sessions
```

On Windows you can write folders as `C:\Users\sam\...` too; results show them with `/`. Only the folders in that file are read then. The names are yours to choose; results show them, and `--account work` searches one account. Without the file, accounts have no names.

agy keeps a list of what you typed in `history.jsonl`, next to `brain`. If you copy `brain` somewhere else, copy that file too. Without it, Marrow takes everything in there for the work of scripts, and `marrow list` and `--mine` leave it out.

Two more files are optional, with one name on each line:

- `~/.marrow/ignore`: other commands whose calls and results should stay out, such as another history search. For `marrow again`, Marrow keeps what they searched for if it is in quotes or comes after `search`, `find` or `query`, as in `oldsearch "disk full"` or `oldsearch search disk full`.
- `~/.marrow/programs`: your own programs that start Codex sessions, so that what they send isn't taken for something you typed. Write each name as it stands after `originator` in the first line of such a transcript.

### Leave a project out

Marrow reads all projects in these folders, and an agent in one project can find what was said in another. If that must not happen, for example with work for a client, name the projects to read in `~/.marrow/roots` instead of the folder that holds them all:

```
home	claude	~/.claude/projects/-Users-sam-shop
home	claude	~/.claude/projects/-Users-sam-website
```

Do this before the first run. A project that you leave out later stays in the index until you delete `~/.marrow` or take its sessions out with `marrow forget`. Codex and agy keep the sessions of all projects in the same folders, so for them you can only leave out everything or nothing.

### What it keeps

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
- The index is in `~/.marrow`. Only your user account can read it (on Windows, administrators can too), and it is not encrypted. It takes up about 2 GB for one person's 50,000 transcripts. To keep it in another folder, set `MARROW_HOME` to that folder, for yourself and for your agents, and check that nobody else can read that folder. `roots`, `ignore` and `programs` belong in that folder then, too.
- What looks like a key or a password is replaced by `[secret]` before it is stored. That can't find every one, so treat the index as you treat the transcripts. `marrow raw` prints the original line of a transcript with nothing masked. [SECURITY.md](../SECURITY.md) says more.
- To remove everything it stored, delete `~/.marrow`. The list of sessions you had it forget goes too, so if Marrow runs again, it reads those again.

## How it works

**It ranks stretches of work.** A stretch usually runs from one request of yours to the next: what you asked, what the agent did, and what it said at the end. A long run of work without a new request is split after 150 messages and tool calls. In the transcript of a subagent, or of a session that a script started, a new stretch begins with each brief. A single line is too short to rank well, and a whole session can cover twenty subjects. What you typed counts most, then what the agent wrote, then commands, then their output. In a message of more than 1,500 bytes, each word counts for less, because most of such a message was usually pasted.

**Not every word has to fit.** A stretch does better the more of your words it covers, and better still if they stand close together, within about 600 bytes. The project, the title and the first request of a session count too, since people name those things once and then stop repeating them. That's why eight or ten words work better than two.

**It drops most tool output.** Most of a transcript is tool output, repeated context and wrapping. Marrow drops nearly all of that while reading, masks what looks like a password or key, and packs the rest. The table under [What it keeps](#what-it-keeps) says exactly what stays.

**It reads what is new before each search.** There is no server and no schedule. Before a search or a list, Marrow looks for transcripts that are new or have grown, and reads only the new part. It also compares a few kilobytes of the part it had read, to notice when a transcript was rewritten. If it can't write to its folder, or another Marrow is already reading, it searches what it has. `marrow stats` shows what is stored, without looking for anything new. New text goes into a new file, and a small catalog says which files count, so a run that is cut off keeps what it had finished, and the next one goes on from there.

**It searches by word.** There is no model to download, and a search takes a fraction of a second. If you call a thing by a name that nobody used at the time, Marrow won't guess it. Agents get round that by trying other names.

## Questions

**It finds no transcripts.** It then names the folders it looked in. If yours are somewhere else, list them in `~/.marrow/roots`, along with any of the usual folders you want read too.

**It finds nothing for my words.** Try other names for the same thing. Words in quotes must appear exactly as written, as in `marrow redis "connection refused"`, so leave the quotes out if you aren't sure of the text.

**Codex says that it cannot write in `~/.marrow`.** Codex runs commands in a sandbox that, unless you change it, lets them write only in the project and in temporary folders. Marrow then searches what it read before, so it finds everything but the newest messages. If it has never run outside the sandbox, there is nothing to search yet: run `marrow index` once in your own terminal. To let Codex read the newest messages too, add this to `~/.codex/config.toml`, with your own user folder:

```toml
[sandbox_workspace_write]
writable_roots = ["/Users/sam/.marrow"]
```

**A session is missing.** `marrow index` checks everything again and names the files it could not read. A search leaves out the session that is asking, unless you add `--own`.

**What happens to the index when I update Marrow?** It stays. If a new version stores it in another way, the next command reads all your transcripts once more. For transcripts that are gone, it copies the text from the old index.

**It says that a newer version made the index.** Update Marrow. If you want to stay on the older version, `marrow index --fresh` moves that index into a folder inside `~/.marrow` and makes a new one from your transcripts. The text of transcripts that no longer exist is then only in the index that was moved, and Marrow says how many there are before you decide.

**Letters such as é come out wrong in PowerShell.** That happens when its output goes to another command or into a variable, since PowerShell then expects an older encoding. Run `[Console]::OutputEncoding = [Text.Encoding]::UTF8` first.

**Can I search copies of old transcripts?** Yes. `marrow import DIR` reads a folder that is laid out like your home folder, such as an unpacked backup. In there it looks for the same folders as in your home folder: the usual ones, or those in `~/.marrow/roots` if you have that file.

**How do I remove it?** Run `marrow setup --remove`. If a plugin or skills.sh added the skill, remove it there. Then remove the program with `brew uninstall blood-marrow`, or delete `~/.local/bin/marrow` (`marrow.exe` on Windows) if you used the script. Then delete `~/.marrow`. Your transcripts stay as they are, but the text of those that are already gone is only in that folder.
