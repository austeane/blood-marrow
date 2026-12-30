# Guide

For examples of what agents have used Marrow for, see [ideas.md](ideas.md).

## What it reads and what it keeps

Without any settings, Marrow looks in these folders and leaves out those that don't exist:

| Agent | Folder |
|---|---|
| Claude Code | `~/.claude/projects`, and `projects` in `$CLAUDE_CONFIG_DIR` if you set that |
| Codex | `~/.codex/sessions` and `~/.codex/archived_sessions`, and the same two in `$CODEX_HOME` if you set that |
| agy | `~/.gemini/antigravity-cli/brain` |
| Pi | `~/.pi/agent/sessions`, `sessions` in `$PI_CODING_AGENT_DIR` if you set that, and the folder that `$PI_CODING_AGENT_SESSION_DIR` or `sessionDir` in Pi's own `settings.json` names |
| DeepSeek Harness (DSH) | `~/.dsh/sessions`, and `sessions` in `$DSH_HOME` if you set that |

If your transcripts are somewhere else, or you want to tell accounts apart, list the folders in `~/.marrow/roots`. Each line has a name for the account, then `claude`, `codex`, `agy`, `pi` or `dsh`, then the folder, with one tab between them:

```
home	claude	~/.claude/projects
work	claude	~/.claude-work/projects
home	codex	~/.codex/sessions
home	codex	~/.codex/archived_sessions
```

On Windows you can write folders as `C:\Users\sam\...` too; results show them with `/`. Only the folders in that file are read then. The names are yours to choose; results show them, and `--account work` searches one account. Without the file, accounts have no names.

agy keeps a list of what you typed in `history.jsonl`, next to `brain`. If you copy `brain` somewhere else, copy that file too. Without it, Marrow takes everything in there for the work of scripts, and `marrow list` and `--mine` leave it out.

Pi doesn't write down which requests came from a script, such as those of `pi -p`, so Marrow takes them for yours. When you go back to an earlier message in Pi, `marrow show` says where the new branch begins and from which line it goes on.

DSH has a folder for each session, with a file named after its format, such as `session.v4.jsonl.zstd`. Marrow reads format 4, which DSH 0.4 writes. It leaves out sessions that are only in an older format, and `marrow index` says how many. DSH writes the current format once you continue such a session. When DSH moves to a newer format, Marrow keeps what a session said until then and tells you that the rest is missing. A subagent belongs to the session that started it. A fork is a session of its own, without the part that it copied. DSH doesn't write down which requests came from a script, such as those of `dsh --profile headless`, so Marrow takes them for yours.

Two more files are optional, with one name on each line:

- `~/.marrow/ignore`: other commands whose calls and results should stay out, such as another history search. For `marrow again`, Marrow keeps what they searched for if it is in quotes or comes after `search`, `find` or `query`, as in `oldsearch "disk full"` or `oldsearch search disk full`.
- `~/.marrow/programs`: your own programs that start Codex sessions, so that what they send isn't taken for something you typed. Write each name as it stands after `originator` in the first line of such a transcript.

### Leave a project out

Put one project folder per line in `~/.marrow/exclude`.

```
~/work/shop
~/work/website
```

This leaves out those folders, everything below them and the sessions' subagents. It works for Claude Code, Codex, agy, Pi and DSH. Capitals make no difference. Marrow reads just enough of a new transcript to decide whether to skip it.

**To read only some projects**, put their folders in `~/.marrow/include` instead. Marrow then leaves out everything else, also projects that you start later and sessions that name no folder. You can use both files. `exclude` wins.

Sessions already in the index disappear from search. Change the file to bring them back. To erase the stored text, run `marrow forget --excluded` to see which sessions would go and which transcripts are missing. It shows the newest 20 sessions. To see more, add `--limit 100` to the preview. Check the whole selection before running `marrow forget --excluded --yes`. You can lose the only copy. Forgotten sessions stay out even if you remove the file. With `include`, this takes in every project that isn't named there.

- Codex worktrees under `~/.codex/worktrees` or `$CODEX_HOME/worktrees` count by repository name. For example, `~/work/shop` also covers `~/.codex/worktrees/ab12/shop`. This can include another repository named `shop`. List other worktrees and links separately. With `include`, where a name isn't proof enough, Marrow leaves Codex worktrees out unless you add `~/.codex/worktrees` itself.
- A subagent goes with its parent session, whatever folder it worked in, because what it was told comes from there. `marrow index` says how many are left out for that reason.
- **To let Codex subagents count by their own folder**, put just `yes` in `~/.marrow/codex-subagents-by-folder`. This helps when a session in a project you left out starts a subagent in one that you read. Marrow then keeps only what the subagent wrote and ran itself. Its brief, later instructions and any history copied from the parent stay out, `show` says `[brief left out]`, and `raw` refuses. If Marrow can't tell which turns are the subagent's own, it keeps nothing. **What a subagent writes can still repeat what it was told.** Remove the file to go back.
- Marrow hides sessions whose project or parent it cannot tell. It won't erase them with this command. An id shared with a different project stops removal.
- With a list in place, most agy sessions can disappear. Keep `history.jsonl` next to `brain` and run `marrow index`. Without it, Marrow leaves out all agy sessions. A path in a tool call alone can't tell it the project.
- Run `marrow index` to check the list. It reports lines that match nothing and counts the transcripts it could not place. `marrow stats` also shows the warnings.
- Use a UTF-8 file and full paths. Blank lines and lines starting with `#` are fine. Marrow stops for an unreadable file, a list with no paths, a relative path, `..` or a wildcard. Delete the file to include all projects again.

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

By default Marrow keeps the text when a transcript is deleted. Claude Code deletes transcripts after 30 days unless you change that, so the index may hold the only copy.

To remove a whole session for good, first run `marrow forget ID` to see what would go. Then `marrow forget ID --yes` takes it out of the index and keeps it out. If you pasted a password, change it too. The transcript and any backups can still hold it.

### Remove deleted transcripts

Put just `yes` in `~/.marrow/remove-deleted` and run `marrow index`. Marrow remembers which files are present. The next time it updates the index after one disappears, it removes that file's text from the index on disk. **Marrow can't tell a deletion by Claude Code from one by you.** Both count. Remove the setting file to stop. If you restore a transcript, Marrow can read it again.

For earlier losses, run `marrow forget --deleted`. It counts sessions, files and texts and shows the newest 20 sessions. To see more, add `--limit 100`. Check the whole selection before adding `--yes`. The limit is for previews only.

- Marrow keeps known imports. Older versions did not mark imports. To see those missing files too, run `marrow forget --deleted --include-older`. They may be the only copies from a backup.
- If Claude Code removes both a session's main transcript and its folder from a project, its subagents go too. If the whole project folder disappears, Marrow keeps the text. To include those files in the preview, add `--include-missing-projects`. This requires another readable project under the same root. Check that you haven't moved the project elsewhere.
- DSH removes a session's whole folder when you delete the session. Its text goes when that folder is gone, and stays while the folder still has another file of the session.
- Marrow checks for moves within the folders it reads, including the Codex archive. Turn off automatic removal before moving files elsewhere. An unreadable folder stops removal. Changing the roots starts tracking afresh. Backups and older indexes set aside during an upgrade can still hold the text.

## Privacy

- Marrow makes no network connections, and its index stays on your computer. What a search prints goes to the agent that ran it, and so to the company whose model that agent uses, like everything else your agent reads.
- The index is in `~/.marrow`. By default only your user account can read it (on Windows, administrators can too). Marrow doesn't encrypt it. It takes up about 2 GB for one person's 50,000 transcripts. To keep it in another folder, set `MARROW_HOME` to that folder, for yourself and for your agents, and check that nobody else can read that folder. `roots`, `exclude`, `remove-deleted`, `ignore` and `programs` belong in that folder then, too.
- Marrow replaces likely passwords and keys with `[secret]` before it stores text. It checks common settings, commands, password files, login forms, cookies, authorization headers and signed links. When upgrading an old index, it also checks text whose transcript is gone. It can miss a secret or hide an ordinary word. Treat the index as you treat the transcripts. `marrow raw` prints the original line with nothing masked. [SECURITY.md](../SECURITY.md) says more.
- To remove everything it stored, delete `~/.marrow`. The list of sessions you had it forget goes too, so if Marrow runs again, it reads those again.

### Encrypt the index on Windows

To protect a lost or stolen PC, use [Device Encryption](https://support.microsoft.com/en-us/windows/security/encryption/device-encryption-in-windows) or [BitLocker](https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/) on the drives holding your index and transcripts. [Save the recovery key](https://support.microsoft.com/en-us/windows/security/encryption/back-up-your-bitlocker-recovery-key). Once Windows unlocks a drive, file permissions decide who can read it.

On Windows Pro, [EFS](https://support.microsoft.com/en-us/windows/security/encryption/how-to-encrypt-a-file-or-folder) can also keep other accounts from reading your files on an unlocked NTFS drive. Right-click `.marrow` in your user folder or the folder you set with `MARROW_HOME`. Choose **Properties → Advanced → Encrypt contents to secure data**. Include all subfolders and files. Do the same for your [transcript folders](#what-it-reads-and-what-it-keeps). Windows Home lacks EFS but may have Device Encryption.

[Back up your EFS certificate and private key](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/cipher) with `cipher /x` and keep the backup off the PC. If an administrator resets your password or you reinstall Windows, you can lose access without that backup.

An agent running as you can still read anything you can.

Marrow keeps working in a folder that EFS encrypts, and what it writes there is encrypted too. A [test on Windows](../.github/try-efs.ps1) checks this for every change.

## Use it from a program

A program that asks for many things at once can send them in one run. `marrow batch` reads requests from standard input, one JSON object on each line. `args` holds what you would type after `marrow`:

```bash
marrow batch <<'END'
{"id": "a", "args": ["--json", "--limit", "5", "webhook retry limit"]}
{"id": "b", "args": ["show", "1f0c9a52", "2", "--around", "0"]}
END
```

Each request gets one line back, in the same order: `{"id", "status", "out", "err"}`. `out` is what the single command would print, `err` is what it would say about a problem, and `status` is 0 if it worked. A request that fails doesn't stop the others.

- A batch can only search and `show`. It can have up to 200 requests and 1 MB.
- Marrow reads new transcripts once, before the first request. Your `exclude` and `include` lists and forgotten sessions count for every request.

## How it works

**It ranks stretches of work.** A stretch usually runs from one request of yours to the next: what you asked, what the agent did, and what it said at the end. A long run of work without a new request is split after 150 messages and tool calls. In the transcript of a subagent, or of a session that a script started, a new stretch begins with each brief. A single line is too short to rank well, and a whole session can cover twenty subjects. What you typed counts most, then what the agent wrote, then commands, then their output. In a message of more than 1,500 bytes, each word counts for less, because most of such a message was usually pasted.

**Not every word has to fit.** A stretch does better the more of your words it covers, and better still if they stand close together, within about 600 bytes. The project, the title and the first request of a session count too, since people name those things once and then stop repeating them. That's why eight or ten words work better than two. Inside one session, with `--session`, each text is ranked on its own.

**It drops most tool output.** Most of a transcript is tool output, repeated context and wrapping. Marrow drops nearly all of that while reading, masks what looks like a password or key, and packs the rest. The table under [What it keeps](#what-it-keeps) says exactly what stays.

**It reads what is new before each search.** There is no server and no schedule. Before a search or a list, Marrow looks for transcripts that are new or have grown, and reads only the new part. It also compares a few kilobytes of the part it had read, to notice when a transcript was rewritten. If another Marrow is already reading, it waits for up to a second. If that isn't enough, or if it can't write to its folder, it searches what it has. `marrow stats` normally just shows what is stored. It updates the index too if removal is on or an upgrade or cleanup is due. New text goes into a new file, and a small catalog says which files count, so a run that is cut off keeps what it had finished, and the next one goes on from there.

**It searches by word.** There is no model to download, and a search takes a fraction of a second. If you call a thing by a name that nobody used at the time, Marrow won't guess it. Agents get round that by trying other names.

**It works in other languages.** Capitals and accents don't count, so `cafe` finds "Café" and `ошибка` finds "Ошибка". Japanese, Chinese, Korean and Thai are searched by each two characters that stand together, so a word is found in the middle of a sentence too. Endings such as `retry` and `retried` are matched only in English.

## Questions

**It finds no transcripts.** It then names the folders it looked in. If yours are somewhere else, list them in `~/.marrow/roots`, along with any of the usual folders you want read too.

**It finds nothing for my words.** Try other names for the same thing. Words in quotes must appear exactly as written, as in `marrow redis "connection refused"`, so leave the quotes out if you aren't sure of the text. When the quoted text stands nowhere, Marrow says so and shows what it finds for the separate words.

**It says that nothing matches well.** Even the best result has few of your words, so it is probably about something else. Marrow shows the closest ones anyway. The reverse doesn't hold: when you ask about something that never happened, results about related work can match your words well.

**A long message is cut in the middle.** `marrow show ID LINE --full` prints all of it. That works after the transcript is deleted too, since Marrow keeps the text.

**What is a subagent doing right now?** `marrow show ID --last 3` shows its last three texts, and `--since 20min` what came after that time. The ID can also be the name or path of the transcript.

**Codex says that it cannot write in `~/.marrow`.** Codex runs commands in a sandbox that, unless you change it, lets them write only in the project and in temporary folders. Marrow then searches what it read before, so it finds everything but the newest messages. If it has never run outside the sandbox, there is nothing to search yet: run `marrow index` once in your own terminal. To let Codex read the newest messages too, add this to `~/.codex/config.toml`, with your own user folder:

```toml
[sandbox_workspace_write]
writable_roots = ["/Users/sam/.marrow"]
```

DSH has such a sandbox too, and Marrow says the same there. To let it read the newest messages, add this to `cordis.patch.yml` in `~/.dsh`. The first two settings are DSH's own, which it would otherwise forget:

```yaml
- id: sandbox-policy
  config:
    mode: !!js process.env.DSH_PERMISSION_MODE ?? 'workspace-write'
    workspaceRoot: !!js process.cwd()
    additionalWritableRoots:
      - /Users/sam/.marrow
```

**A session had many subagents, and I want to know which one did it.** A session is one result, however many subagents it had. Add `--subagents` to get each of them as a result with its own id, or `--subagents --session ID` for those of one session. Then `marrow WORDS --session` with the id of a subagent searches only that one.

**A session is missing.** `marrow index` checks everything again and names the files it could not read. A search leaves out the session that is asking, unless you add `--own`.

**What happens to the index when I update Marrow?** It stays. If the format changes, the next search or `marrow index` reads all your transcripts once more. For transcripts that are gone, it copies the text from the old index and checks it for secrets again. It can't recover words a previous version already masked.

**It says that a newer version made the index.** Update Marrow. If you want to stay on the older version, `marrow index --fresh` moves that index into a folder inside `~/.marrow` and makes a new one from your transcripts. The text of transcripts that no longer exist is then only in the index that was moved, and Marrow says how many there are before you decide.

**Letters such as é come out wrong in PowerShell.** That happens when its output goes to another command or into a variable, since PowerShell then expects an older encoding. Run `[Console]::OutputEncoding = [Text.Encoding]::UTF8` first.

**Can I search copies of old transcripts?** Yes. `marrow import DIR` reads a folder that is laid out like your home folder, such as an unpacked backup. In there it looks for the same folders as in your home folder: the usual ones, or those in `~/.marrow/roots` if you have that file.

**How do I remove it?** Run `marrow setup --remove`. If a plugin or skills.sh added the skill, remove it there. Then remove the program with `brew uninstall blood-marrow`, or delete `~/.local/bin/marrow` (`marrow.exe` on Windows) if you used the script. Then delete `~/.marrow`. Your transcripts stay as they are, but the text of those that are already gone is only in that folder.
