# Contributing

Bug reports and small fixes are welcome. For anything larger, such as support for another agent or a change to how results are ranked, please open an issue first.

## Never share real transcripts

Transcripts hold private text and sometimes keys. In issues, tests and pull requests, use made-up ones. A single made-up line that shows the problem is best.

## Build and test

You need [Blood](https://github.com/anomalyco/blood) 0.0.19 and Clang 16 or later. Blood is young and changes often, so use exactly this version.

```bash
blood check && blood lint && blood test
blood build marrow.main -o ./marrow
python3 tests/indexing.py          # runs ./marrow on made-up transcripts
```

The tests make their own home folder and never read yours. To try your build by hand without touching your real index, set `MARROW_HOME` to an empty folder.

## Where things are

| File | What it does |
|---|---|
| `main.blood` | the commands and what they print |
| `walk.blood` | finds transcripts |
| `record.blood` | reads one line of a transcript of each agent |
| `trim.blood` | decides what is kept and masks secrets |
| `library.blood` | keeps the list of transcripts and brings the index up to date |
| `writer.blood`, `segment.blood` | write and read the files of the index |
| `search.blood` | ranks sessions and picks passages |
| `show.blood` | prints sessions |

A change to what is read, kept or masked needs a test. If you change how the index is stored, also raise the number in `FORMAT` in `library.blood`. People then have to run `marrow index --fresh`, and the text of transcripts they no longer have stays behind in the old index, so do this only when there is no other way.

To add an agent, you need to know where it keeps its transcripts and what one line looks like. Put a made-up example of each kind of line in the issue.
