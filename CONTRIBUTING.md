# Contributing

Bug reports and small fixes are welcome. For anything larger, such as support for another agent or a change to how results are ranked, please open an issue first.

## Never share real transcripts

Transcripts hold private text and sometimes keys. In issues, tests and pull requests, use made-up ones. A single made-up line that shows the problem is best.

## Build and test

You need [Blood](https://github.com/anomalyco/blood) 0.0.22 and Clang 16 or later. Blood is young and changes often, so use exactly this version.

```bash
blood check && blood lint && blood test
blood build marrow.main -o ./marrow
```

The Windows program is made in two steps: `.github/windows-objects.sh` compiles it on a Mac or on Linux, and `.github/link-windows.ps1` links it on Windows, with the C library inside, so that it runs where Visual C++ isn't installed. `.github/workflows/windows.yml` does both and runs the tests on Windows, where Blood is still experimental.

The tests run the whole program on made-up transcripts. They make their own home folder and never read yours. To try your build by hand without touching your real index, set `MARROW_HOME` to an empty folder.

## Where things are

| File | What it does |
|---|---|
| `main.blood` | the commands and what they print |
| `paths.blood` | the home folder, and how paths are written on each system |
| `folders.blood` | tells which folders and transcripts have changed since the last look |
| `disks.blood` | tells on which disks the date of a folder can be trusted |
| `walk.blood` | opens folders and lists the transcripts in them |
| `record.blood` | reads one line of a transcript of each agent |
| `trim.blood` | decides what is kept and masks secrets |
| `library.blood` | keeps the list of transcripts and brings the index up to date |
| `writer.blood`, `segment.blood` | write and read the files of the index |
| `merge.blood` | joins small files of the index into larger ones |
| `forget.blood` | takes sessions out of the index for good |
| `search.blood` | ranks sessions and picks passages |
| `show.blood` | prints sessions |
| `asked.blood` | reads out of a command what it looked up in past sessions |
| `again.blood` | groups those searches for `marrow again` |
| `upgrade.blood` | carries the text of an older index over |
| `setup.blood` | adds the skill to the agents on this computer; it holds the same text as `skills/marrow/SKILL.md`, so change both |

A change to what is read, kept or masked needs a test. If you change how the index is stored, raise the number in `FORMAT` in `library.blood` and add the old number to `CARRIED` in `upgrade.blood`. The next command then reads every transcript into a new index and copies the text of those that are gone out of the old one. For that, Marrow must still be able to read the old files:

- If the files are laid out as before, there is nothing more to do.
- If the layout of the catalog or the segments changes, first copy the code that reads the old one into `upgrade.blood`, and use it in `old_catalog` and `old_texts` for that number.

`tests/format-6` and `tests/format-7` are small indexes of made-up sessions, and the tests check that every later version can still search them. When you raise the number, add one of the new format next to them. Never change one that is there.

To add an agent, you need to know where it keeps its transcripts and what one line looks like. Put a made-up example of each kind of line in the issue.
