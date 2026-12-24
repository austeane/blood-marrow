# A benchmark for tools that search past agent sessions

An agent needs something from an earlier session. The benchmark asks two things about that:

1. **The search.** Does the tool put the right session first, and is the answer on screen?
2. **The agent.** Does a real agent that has only this tool give the right answer, and how much must it read for that?

Every tool gets the same transcripts, the same questions, the same machine and the same scoring.

There are two sets of questions. We wrote one of them. The other is [recall-eval](https://huggingface.co/datasets/huggingface/recall-eval) by Hugging Face, who make a search tool of their own ([funes](https://github.com/huggingface/funes)) and had nothing to do with this one.

`python3 table.py` prints the totals of our own runs, which are in `results/`.

## Try it

This takes 5 to 10 minutes and compares Marrow with ripgrep on 139 public sessions. You need Python 3.9 or later, [uv](https://docs.astral.sh/uv/), [ripgrep](https://github.com/BurntSushi/ripgrep) and Marrow. Run it in this folder:

```bash
mkdir -p tools && cp "$(command -v marrow)" tools/marrow
uv run --with pyarrow python3 get_recall_eval.py data-re
python3 run.py data-re tools out-re --questions data-re/questions.jsonl --tools marrow,ripgrep
```

The second command downloads about 30 MB. Add `--limit 20` to the last one to ask only the first 20 questions. The benchmark uses its own folders: it doesn't touch your transcripts or your Marrow index.

## Run all of it

```bash
# recall-eval's funes-memory set: 139 sessions, 240 questions
python3 run.py data-re tools out-re --questions data-re/questions.jsonl

# our own set: 872 sessions (315 MB to download), 72 questions
python3 get_data.py data
python3 run.py data tools out

# real agents answer with each tool; needs a Mac and the `claude` command, signed in
python3 agents.py data tools out-agents --check   # shows what an agent can reach
python3 agents.py data tools out-agents

# the same amount of text for each tool
python3 budget.py data-re tools data-re/questions.jsonl budget.json marrow

# is a new session found at once, is a deleted one kept, is a key masked
python3 behaviour.py tools work
```

With all tools, each set takes about 3 hours on an M4 Max. Most of that is funes, memex and claude-history making or using embeddings. cass with embeddings (`cass-hybrid`) comes on top: its index took 48 minutes on the first set, and on the second it did not finish. The agents take 1 to 2 hours for all tools and cost about 34 dollars at list prices, and the grading comes on top.

`run.py` leaves out a tool that is not in `tools/`. Add `--tools marrow,memex` to run only some. On a Mac, every run is cut off from the network. On Linux it is not, so there a tool may go online.

**The programs.** Put each one from its own release page at this path:

| Tool | Version | Path | Also needs |
|---|---|---|---|
| Marrow | 0.1.0 | `tools/marrow` | |
| [memex](https://github.com/nicosuave/memex/releases) | 0.41.1 | `tools/memex/memex` | |
| [funes](https://github.com/huggingface/funes/releases) | 1.15.0 | `tools/funes/funes` | `jq`, and [funes-integrations](https://github.com/huggingface/funes-integrations) (we used commit `30837b3`) in `tools/funes/integrations` |
| [cass](https://github.com/Dicklesworthstone/coding_agent_session_search/releases) | 0.12.0 | `tools/cass/cass` | |
| [fast-resume](https://github.com/angristan/fast-resume/releases) | 2.17.0 | `tools/fr/fr/fr` | |
| [ccrider](https://github.com/neilberkman/ccrider/releases) | 1.23.1 | `tools/ccrider/ccrider` | |
| [claude-history](https://github.com/raine/claude-history/releases) | 0.1.83 | `tools/chist/claude-history` | its `lib` folder beside it |
| [episodic-memory](https://github.com/obra/episodic-memory) | 1.6.0 | `tools/episodic` | Node.js; run `npm install github:obra/episodic-memory#v1.6.0` in that folder |

**The models.** Tools with embeddings download a small model when they first run. Because the benchmark cuts them off from the network, let each one download its model first, then copy the model's folder to `tools/models/cass`, `tools/models/memex`, `tools/models/claude-history` or `tools/models/funes`. The `models` and `env` entries in `tools.py` say where each tool keeps it. episodic-memory keeps its model among its own packages.

**The guides for the agent test.** Each agent gets the guide that its tool ships. Copy them to `tools/guides/`:

| File | From |
|---|---|
| `marrow.md` | `skills/marrow/SKILL.md` in this repository |
| `memex.md` | `skills/memex-search/SKILL.md` |
| `funes.md`, `funes-recall.md` | `claude/claude-plugin/funes/skills/funes/SKILL.md` in funes-integrations, `docs/recall.md` in funes |
| `cass.md` | `SKILL.md` |
| `claude-history.md` | `skills/claude-history/SKILL.md` |
| `episodic-memory.md`, `episodic-memory-tools.md` | `SKILL.md` and `MCP-TOOLS.md` in `skills/remembering-conversations` |

**To add a tool,** add one entry to `tools.py`, which explains each field. Corrections from the authors of any tool are welcome.

## The transcripts

**recall-eval, funes-memory:** the 139 sessions in which funes was made (94 Claude Code, 38 Codex, 7 pi). The set holds messages and not the agents' own files, so `get_recall_eval.py` writes each message back as a record in its agent's format. The pi sessions are written as Claude Code, because not every tool reads pi.

**Our own set:** 872 sessions (772 Claude Code, 100 Codex) from seven public repositories under MIT or Apache-2.0. They come from [SWE-chat](https://huggingface.co/datasets/SALT-NLP/SWE-chat) (Baumann et al. 2026, [paper](https://arxiv.org/abs/2604.20779), ODC-BY), in the [copy](https://huggingface.co/datasets/cfahlgren1/SWE-chat) that keeps each agent's own file format. That copy has tool results cut at 10 KB. Whole projects were taken, so many sessions are about nearly the same thing. `sessions.tsv` lists them.

Both are fetched at one fixed revision. This repository holds only the questions, the search words, the short answers in `questions.jsonl` and what the agents answered.

## The questions

**recall-eval:** 240 questions, written and checked by its authors. Claude Sonnet saw only the questions and wrote search words for them (`recall_eval_words.jsonl`).

**Our own set:** 72 questions, each about one passage picked at random (`sample.py`, fixed seed): 34 on something the agent wrote, 17 on something the person typed, 21 on what a command printed.

1. One Claude Sonnet session saw the passages. It wrote what a person would want to know weeks later, without the answer or unusual words from the passage, and copied out short strings that prove the answer was found.
2. Another Sonnet session saw only those needs, never the passages, and wrote the search words.

Tools advise different ways of asking. So each question is asked in three ways, and the tables take the one that suits each tool best: `short` (2 to 4 words), `words` (6 to 12 words) and `sentence`. cass looks for all words unless they are joined with `OR`, so it is run both ways (`cass`, `cass-or`).

## What is measured

| | |
|---|---|
| first, top 5 | the right session is first, or among the first five |
| answer shown | the answer is in what the tool prints for its documented agent command. Our set: one of the answer strings. recall-eval: eight words in a row that stand only in the messages that answer |
| after opening | the same, once the first hit is opened with the tool's own read command |
| tokens | characters printed, divided by four; the second number includes opening the first hit |
| ms, MB | time and peak memory of one search, with starting the program |
| index | time, and size on disk without the downloaded model |

With 240 questions, a difference of about 7 points can be chance. With 72, about 12.

`results/` holds no times for these two sets. The tools ran at different moments on a Mac that was busy with other work, so their times can't be compared. [docs/comparison.md](../docs/comparison.md) has times from a large history, where the tools took turns.

funes also publishes its own hits on recall-eval. `score_hits.py QUESTIONS HITS` turns those into the same "first" and "top 5".

## The same amount of text

funes prints six times as much per search as Marrow, so "answer shown" compares two different trade-offs. `budget.py` lets Marrow print about as much text as funes:

| | 240 questions: answer shown, tokens | Our 72 |
|---|---|---|
| Marrow, as it is | 48%, 790 | 33%, 740 |
| Marrow, `--limit 100` | 48%, 3,790 | 33%, 3,750 |
| Marrow, first hit opened | 58%, 1,600 | 42%, 1,290 |
| Marrow, first four hits opened | 63%, 4,270 | 46%, 3,290 |
| Marrow, all six opened | 64%, 6,060 | 49%, 4,690 |
| funes, as it is | 75%, 4,830 | 69%, 3,630 |

So funes shows the answer more often with the same amount of text, too. All rows use 6 to 12 words. funes with less text has not been measured yet; `budget.py` can do it.

More sessions add nothing for Marrow, since the later ones are single lines. On the 240 there are 44 questions where funes shows the answer and Marrow doesn't after four hits are opened, and 15 the other way round. In nearly all of the 44, the answer stands in what a person or an agent wrote, which Marrow keeps whole, and in 29 Marrow had the right session first. In those 29, the answer stood in a message that Marrow had shown a piece of 7 times, 1 or 2 messages away 5 times, 3 to 10 away 5 times and further away 12 times. So Marrow often finds the right session and shows the wrong part of it.

## The agent test

36 of our 72 questions, picked at random with a fixed seed. For each one, a new Claude Sonnet agent gets the question, one tool and that tool's own guide for agents. It can run only that program. `onlytool.py` sees to that: the Mac's sandbox blocks the network, every other program and every file outside the test data. Agents without a search tool get grep, rg, jq, cat and the like over the transcript folders.

A separate Sonnet session compares each answer with the passage that holds it: right, partly, wrong or not found. It grades each answer three times, and the grade given most often counts. It is not told which tool was used. We checked about 50 of the 252 grades ourselves, among them every one that was not "right". Claude Opus then graded all 252 answers in the same way (`results/agents-graded-by-opus.json`). No tool moved by more than two right answers: 36 for Marrow, 35 for memex, 34 each for episodic-memory, funes and only grep, 33 for claude-history and 32 for cass. The tables show Sonnet's grades.

- **Tokens read** is what the tool printed over the whole question, in characters divided by four. The table gives the median. The tool's guide, which every agent also reads, is not counted (1,300 tokens for Marrow, 1,700 to 7,300 for the others).
- **Dollars** are what Claude Code reports for one answer at list prices, with the guide and all reading, without the grading.
- **episodic-memory** was tested on 23 December, later than most of the others. Its skill tells agents to use its MCP server, so they got that server's two tools, `search` and `read`, in the same sandbox. Its skill prefers a separate search agent (Claude Haiku), which reads the sessions and hands back a summary. We used its second way, without that agent, so that the same model reads everything for every tool. With the search agent the main agent would read less. Its summaries were off, since Claude would write them over the network.
- **Marrow** was tested again on 23 December, with the build that was released as 0.1.0 and its guide. Two earlier builds had 35 and 36 right.
- **A tool that always fails** (`broken`) got 0 of 8, so the agents don't know the answers from elsewhere.
- **With 36 questions, a gap of up to 5 right answers can be chance.** The highest had 35 and the lowest 31 (p = 0.2).
- **Each agent had one try per question.** Another run would give slightly other numbers.
- **cass** had word search only here. memex and claude-history had their search with embeddings, funes its normal one.
- **A better guide helps.** A tool whose guide is clearer to agents does better in this test.

In `results/agents/`, a machine's name, a network address and the names in folder paths are masked in the answers. `calls` is the number of commands.

## Known limits

- The author of Marrow wrote the scripts and the 72 questions. The questions were fixed before any tool was run on them. recall-eval's were not written by us.
- Claude Sonnet wrote our 72 questions and all search words, answered in the agent test and graded the answers, each in separate sessions. Opus' grades above check only the last step.
- funes was tuned on recall-eval, as its authors say, so its score there is not a blind test.
- "Answer shown" is not recall-eval's own score, which counts the messages in the first eight hits.
- "First" counts only the sessions named as right. Another may hold the same answer; `rank_any` in the output counts those too on our set.
- A tool that prints a whole session on opening (ccrider) or has no read command (fast-resume) gets no "after opening" score of its own.
- Tools with an MCP server are tested through their command line, except episodic-memory in the agent test: its command line can only print whole sessions.
- cass with embeddings (`cass-hybrid`) has results on recall-eval only. It was stopped before the whole questions, so only totals are kept.
- 872 sessions is a few weeks of heavy use, so there are also times for a large history.

## The large history

50,909 transcripts (24,825 sessions, 10 GB) that one person kept over 17 months. They are private, so nobody else can repeat this part.

- **The transcripts were rebuilt from Marrow's own index**, because many originals are gone. Tool results are shortened to their ends, there is no thinking and there are no images, and Codex and agy sessions are written as Claude Code. Every tool read the same files.
- **The 30 questions** were taken at even steps from 80 that had been kept hidden while Marrow was tuned; only total scores were seen. Marrow's own search options were removed from them. Marrow still has an advantage here, since it was developed on this history.
- **Times:** in each run, the tools took turns on every question, so that a busy moment hits all of them. Not all tools were in the same run; [docs/comparison.md](../docs/comparison.md) says which, and how busy the Mac was.
- **Memory** is the peak footprint that macOS reports for the program. It leaves out the parts of index files that the system keeps in memory while they are read. cass had up to 7 GB of those.
- **New sessions:** Marrow and claude-history look for them at each search, so their times include that. memex, with its default setting, did not find a session written a moment before in our test. Its documents say it takes in what the Mac's file journal names, and otherwise walks the folders once an hour. With `index_freshness = "strict"` it found the session at once. We timed it with the default.
- **cass** ran as version 0.11.0, without its copy of the transcripts, which would take another 10 GB. Its index took about 44 minutes: 31 to store all transcripts and 13 more for the word index. The Mac slept for about 132 minutes in the middle, and that is subtracted. It used 18 minutes of processor time and at most 9.3 GB of memory (29 GB with mapped files), at low priority on a busy Mac. The index is a database of 9.1 GB and a word index of 19.7 GB.
- **Why not cass 0.12.0?** The newest version is much slower at making an index on this Mac: on our 872 public sessions it had 333 and 388 of them after 80 s, where 0.11.0 had read all of them after 60 and 65 s. In 0.12.0 the index thread mostly sleeps while it waits for its own database. 0.12.0 can't search an index made by 0.11.0 until that is converted ([issue 596](https://github.com/Dicklesworthstone/coding_agent_session_search/issues/596)), so both steps use 0.11.0. On our 872 sessions 0.11.0 needed 111 s for everything and found about as much as 0.12.0: the right session first in 40% (0.12.0: 35%), in the top five in 72% (71%), the answer shown in 14% (14%).
- **episodic-memory** read the whole history with `sync`, the command its README names first, in 3 hours 25 minutes and 4 hours 50 minutes of processor time. Its log says it went through all 50,909 transcripts and left out 37 exchanges for being too long. It ran without its summaries, which Claude would write over the network and which its search does not use. Its other command, `index --cleanup`, ran out of memory at Node's default limit of about 4 GB, because it keeps every session in memory until it has read them all.
- **Whole questions:** the 30 were kept as search words only. The whole questions were written afterwards from the search words, without looking at the answers. Marrow, episodic-memory and funes got both. Marrow found less with whole questions: the right session first for 15 instead of 18, and in the top five for 22 instead of 25. funes found more: first for 6 instead of 3, and in the top five for 27 instead of 25.
- **funes** read the whole history in 5.6 hours and 3.7 hours of processor time; it also uses the GPU. It ran in parts, with pauses between them, because in one go, by our estimate, the older versions of its index would have filled the disk. The waits and one pause of 50 seconds are subtracted. The compactions of its index, which we started ourselves between the parts, are counted: 39 minutes. In everyday use funes adds a few sessions at a time, so most people won't meet this. Its index is 23 GB.
- **The estimates for memex and claude-history with embeddings** come from 502 sessions picked at random (345 MB), multiplied by 29 to 38 (for claude-history, which leaves out subagents, by 29 to 50). memex used the processor, claude-history up to ten cores at the lowest priority, so for it we give processor time.
