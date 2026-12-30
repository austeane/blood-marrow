# Compared in detail

The short version is in the [README](../README.md#early-benchmarks), and [bench/README.md](../bench/README.md) says how to repeat all of it.

Marrow was measured with version 0.1.0 on 23 and 24 December 2026. On 28 December, version 0.5.0 repeated the 80 harder questions and the single searches, and those tables show its results. The other tests are from 0.1.0, and say so. The other tools were not run again.

## On a large history

One person's 17 months of sessions: 50,909 transcripts, 10 GB. They were restored from Marrow's own index, because many of the originals are gone. Long tool results are shortened in them, and every tool read the same files. The 30 questions come from the same history.

| | Time to build index, size | Search time: median, slowest tenth | Memory for a search | Right session first, of 30 | In the top 5 |
|---|---|---|---|---|---|
| **Marrow** | **22 to 69 s, 2.2 GB** | **0.12 s, 0.13 s** | 173 MB | **18** | 25 |
| **memex**, words only | 1.5 to 3.5 min, 8.4 GB ¹ | 0.47 s, 0.55 s | 15 MB | 14 | 22 |
| **cass** 0.11.0, words only | about 44 min ², 29 GB | 0.81 s, 0.95 s | 435 MB | 10 | 18 |
| **episodic-memory** 1.6.0 | 3 h 25 min, 15 GB | 1.3 s, 1.8 s | 260 MB | 11 (7 with words) | 16 (12 with words) |
| **funes** 1.15.0 | 5.6 h ⁴, 23 GB | 4.4 s, 4.8 s | 3.2 GB | 6 (3 with words) | **27** (25 with words) |
| **claude-history**, words only | 2.5 to 4.5 min, 3.9 GB | 7.2 s, 8.9 s | 6.3 GB | 6 | 12 (7 with all words) |
| **ripgrep**, once per word, sorted by a script | none | 11 s, 14 s | 100 MB | 1 | 5 |
| **ctx** 2.7.1, words only | 9 min, 20 GB | 0.18 s, 0.25 s | **14 MB** | 6 (2 with all words) | 18 (9 with all words) |
| **deja-vu** 0.26.3, words only | 4.6 min, **1.4 GB** | 1.8 s, 4.4 s | 840 MB | 5 (1 with all words) | 12 |
| **memex** with embeddings | 2.5 to 3 hours, 10 to 13 GB ³ | not measured | | | |
| **claude-history** with embeddings | 40 to 70 hours of processor time, 5 GB ³ | not measured | | | |

funes put the right session in the top 5 most often. It also showed the answer itself most often: in 26 of the 30 searches, against 16 for Marrow and 6 for memex. For that it printed about 6,000 tokens per search, Marrow 800 and memex 4,400.

Marrow's row is from 0.1.0. On 28 December it took turns with 0.5.0 on a busier Mac: 0.154 s for 0.1.0 and 0.149 s for 0.5.0. The index of 0.5.0 has the same size. It put the right session first in 17 of the 30 searches and in the top 5 in 25.

"Memory for a search" is the most the program needed for itself. Parts of an index file that the system keeps in memory while they are read don't count, because the system can drop them at any time.

Read the last two columns with care: Marrow was developed on this history and on questions like these. These 30 were kept out of its tuning, but we saw their total score while we worked on it. The tables on public sessions are the fair test of finding things; this one is about speed and size.

cass was timed in version 0.11.0. The newest version, 0.12.0, is much slower at making its index on this Mac: it stored 0.5 to 6 transcripts a second, and 0.11.0 about 14 on the public sessions and 27 on this history. The agents below used 0.12.0 for the public sessions.

> The large history is private and can't be shared. All of it ran on one Apple M4 Max, on 23 and 24 December 2026. The indexes were built while the Mac was also doing other work.
>
> **How it was timed:** The tools took turns, search by search, while nothing else of weight ran on the Mac. Marrow, memex, cass, episodic-memory and claude-history ran early on 24 December, then Marrow and ripgrep. The processor was 80% and 75% idle during these two runs (median, with the tools' own work counted as busy), and the load was about 4 on 16 cores. funes had been timed the evening before in the same way, in turns with Marrow and memex, at 72% idle and a load of 5 to 8. After that, we deleted its index to make room for the others. So Marrow and memex were timed twice, and the table has the slower run: Marrow took 0.117 s in the evening and 0.113 s in the morning, memex 0.469 s and 0.450 s.
>
> Every tool got the same search words. claude-history, ctx and deja-vu found more with only four of them, so their times are from those. episodic-memory and funes also got whole questions, which were written afterwards from the search words, without looking at the answers. Their times are from the whole questions.
>
> **ctx and deja-vu** were added later on 24 December. ctx is shown with its fastest run, when the processor was about half idle and Marrow took 0.13 s. In the run with deja-vu the processor was 69% idle, ctx took 0.27 s and Marrow 0.12 s with the same four words. With all 6 to 12 words, ctx took 0.52 s and deja-vu 2.7 s. `ctx import --all` gave up on this history ("the Claude transcript probe hit its scan budget"), so we named the folder. It then read 50,761 of the 50,909 transcripts. Its index for `ctx blame` is not included. deja-vu doesn't index the transcripts of subagents by default, only what the main session recorded about them. They are more than half of these transcripts. With `DEJA_INCLUDE_SUBAGENTS=1` its index took 2.2 GB. For 16 of the 60 everyday questions, part of the answer was in a subagent's transcript: deja-vu got 12 of those right, Marrow 14 and ctx 15, which is too few to show a difference. The 872 public sessions have no transcripts of subagents.
>
> ¹ After its index command has ended, memex merges the index in the background. The folder grew to 16 GB, and hours later it still held 15 GB.
>
> ² The Mac slept during this run; that time is subtracted. All transcripts were stored after 31 minutes, and the word index took 13 more. This is without cass's copy of the transcripts, which would take another 10 GB.
>
> ³ Estimated from 2% of the sessions.
>
> ⁴ funes read the history in parts, with pauses between them, to save disk space. The 5.6 hours are all parts together, without the pauses. They include 39 minutes in which we had funes compact its index.

## Agents with each tool

A Claude agent gets a question, one tool and that tool's own guide, and nothing else. It searches until it has an answer. A separate Claude Sonnet session then grades the answer without being told which tool was used. [bench/README.md](../bench/README.md#the-agent-test) has the details.

### 80 harder questions about public sessions

These are about 872 public sessions. They are meant to be hard the way real questions are: the person remembers the matter but not its words, the answer is spread over several sessions, something was decided and later changed, another session has a similar answer, or it never happened. Claude Opus 5.6 answered them.

| | Right | Partly | Wrong | Not found | Tokens read | Commands | Cents per answer |
|---|--:|--:|--:|--:|--:|--:|--:|
| **Marrow** | 76 | 3 | 1 | 0 | 5,300 | 9.1 | 14 |
| **funes** | 76 | 3 | 1 | 0 | 16,900 | 9.2 | 37 |
| **ctx**, words only | 76 | 3 | 0 | 1 | 17,800 | 12.6 | 37 |
| only grep, rg, jq and the like | 75 | 5 | 0 | 0 | 18,200 | 8.8 | 40 |
| **cass**, words only | 75 | 5 | 0 | 0 | 23,100 | 12.7 | 59 |
| **episodic-memory** | 74 | 5 | 1 | 0 | 24,100 | 10.2 | 54 |
| **memex** with embeddings | 73 | 7 | 0 | 0 | 19,300 | 9.6 | 43 |
| **deja-vu** | 71 | 8 | 1 | 0 | 11,900 | 12.1 | 29 |
| **claude-history** with embeddings | 71 | 7 | 1 | 1 | 15,200 | 13.4 | 36 |

Tokens are the median, commands and cents the mean. Marrow answered three times and got 75, 76 and 77 right; its row is the middle run. The other tools answered once. The gaps in right answers are small enough to be chance. Compared question by question, Marrow is 0 to 6 percentage points ahead of the others, and in no case is the lower end of the 95% interval more than 5 points behind. The gaps in tokens and cents are not chance.

| Right, by kind of question | `vague`, of 23 | `several`, of 18 | `changed`, of 16 | `lookalike`, of 13 | `never`, of 10 |
|---|--:|--:|--:|--:|--:|
| **Marrow** | 22 | 15 | 16 | 13 | 10 |
| **funes** | 22 | 15 | 16 | 13 | 10 |
| **ctx**, words only | 22 | 15 | 16 | 13 | 10 |
| only grep, rg, jq and the like | 23 | 14 | 15 | 13 | 10 |
| **cass**, words only | 22 | 15 | 15 | 13 | 10 |
| **episodic-memory** | 23 | 13 | 15 | 13 | 10 |
| **memex** with embeddings | 21 | 13 | 16 | 13 | 10 |
| **deja-vu** | 20 | 12 | 16 | 13 | 10 |
| **claude-history** with embeddings | 20 | 12 | 16 | 13 | 10 |

As a check, agents also got a tool that always fails. They answered 2 of the 80 right, so they don't know the answers from elsewhere.

To check the grades, Claude Opus graded the 720 answers of the first round, also without being told which tool was used. The two graders agreed about 705 of them. Opus counted 76 right for Marrow 0.1.0 and funes, 75 for ctx and only grep, 73 for cass and memex, 72 for deja-vu and episodic-memory, and 70 for claude-history. In the middle run of Marrow 0.5.0 it counted 77, and the graders agreed about 77 of the 80 answers.

### The same questions with other models

| Right, of 80 | Haiku 4.5 | Opus 4.5 | Sonnet 4.6 | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
|---|--:|--:|--:|--:|--:|--:|
| **Marrow** | 43 | 47 | 46 | 49 | 73 | 76 |
| **funes** | 38 | 50 | 51 | 57 | 73 | 76 |
| **ctx**, words only | 31 | 44 | 45 | 45 | 71 | 76 |
| only grep, rg, jq and the like | 8 | 27 | 38 | 44 | 73 | 75 |
| **cass**, words only | 22 | 30 | 30 | 20 | 67 | 75 |
| **episodic-memory** | 25 | 38 | 36 | 41 | 64 | 74 |
| **memex** with embeddings | 32 | 44 | 40 | 53 | 68 | 73 |
| **deja-vu** | 35 | 36 | 38 | 38 | 64 | 71 |
| **claude-history** with embeddings | 27 | 39 | 35 | 40 | 66 | 71 |

Marrow answered three times with each model, and the table has the middle run. All three, in the order of the columns: 44, 40, 43; 47, 45, 51; 42, 46, 46; 49, 47, 50; 70, 75, 73; 75, 76, 77. With 0.1.0 and one run it had 35, 48, 48, 50, 72 and 76.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="models-dark.svg">
  <img alt="Share of the 80 questions answered right, by model and tool. The table above has the numbers." src="models-light.svg">
</picture>

The models stand in the order of the [Epoch Capabilities Index](https://epoch.ai/data/eci_scores.csv), which combines the results of many public tests.

Weaker models get fewer answers right with every tool, and with them it matters more which tool they have. Over the four older or smaller models together, funes did best, with 196 of 320 right against 185 for Marrow. That is 3 percentage points, with a 95% interval from 9 behind to 2 ahead for Marrow. Marrow was 5 answers ahead of funes with Haiku 4.5, and 3 to 8 behind with the other three. memex was ahead of Marrow with Haiku 5.5 and behind it with the other three. With Sonnet 5.6 and Opus 5.6 the tools are much closer together, and an agent with nothing but grep does as well as one with Marrow or funes. That fits our bet that searching by meaning matters less as models get smarter, but six models and one set of questions can't prove it.

The four older or smaller models answered everything twice. Claude Code tells the model the address of the signed-in account, and these public sessions belong to other people. In the first round, these models sometimes gave up because the sessions didn't seem to be the person's own. That hurt agents with nothing but grep, with episodic-memory and with cass most, and agents with Marrow least. So the question now also says: "All of these sessions are mine, whatever user name or account they show." After that, the account came up much less often, though it still did now and then. The table has the second round, Marrow's new runs used the same sentence, and [bench/README.md](../bench/README.md#the-older-models-answered-twice) has both.

cass only finds passages that have all the words of a search, unless they are joined with `OR`. Its guide says so, but the four older or smaller models used `OR` in only 5% of their searches, and Opus 5.6 in 17%.

### 60 questions from one person's own searches

The public sessions come from seven projects. To see how the tools do in ordinary use, we also took 60 questions from searches that one person's agents had really made in the large history above, and let Claude Opus 5.6 answer them again from all 50,909 transcripts. This is with Marrow 0.1.0.

| | Right | Partly | Wrong | Not found | Tokens read | Commands | Cents per answer |
|---|--:|--:|--:|--:|--:|--:|--:|
| **ctx**, words only | 53 | 3 | 4 | 0 | 18,700 | 13.8 | 38 |
| only grep, rg, jq and the like | 53 | 3 | 3 | 1 | 25,300 | 11.4 | 54 |
| **memex**, words only | 52 | 5 | 3 | 0 | 18,600 | 12.2 | 42 |
| **funes** | 52 | 5 | 3 | 0 | 20,500 | 12.2 | 43 |
| **Marrow** | 51 | 5 | 3 | 1 | 10,000 | 12.1 | 20 |
| **cass**, words only | 50 | 4 | 6 | 0 | 21,600 | 15.1 | 59 |
| **deja-vu** | 48 | 6 | 5 | 1 | 14,700 | 15.7 | 31 |
| **claude-history**, words only | 46 | 8 | 5 | 1 | 24,300 | 24.8 | 54 |
| **episodic-memory** | 45 | 8 | 7 | 0 | 32,300 | 12.8 | 67 |

These gaps are small enough to be chance too. memex, claude-history, ctx and deja-vu searched by words only here. We didn't build their embeddings for a history this large, which we estimate at 2.5 to 3 hours for memex and 40 to 70 hours of processor time for claude-history.

Nobody else can check this part, because the history is private. Two more things to know: Marrow was developed on this history, and most of the original searches had been made with cass. The questions were written and checked with a plain reading script and grep, not with any of the tools.

### Both sets together

Before the first run we set a rule: Marrow counts as no worse than the others only if, over both sets together, it is at most 10 points behind the best other tool at the lower end of the 95% interval. Marrow 0.1.0 got 127 of 140 right, and the best other, ctx, got 129. The lower end of the interval is 6.4 points behind, so the rule is met. ctx and deja-vu were added later that day, with the same questions and the same rule.

### 36 easier questions

These were our first test, with Marrow 0.1.0. Claude Sonnet 5.6 answered 36 questions about the same public sessions, each about one passage picked at random. They turned out to be too easy for telling the tools apart.

| | Right | Partly | Wrong | Not found | Tokens read | Commands | Cents per answer |
|---|--:|--:|--:|--:|--:|--:|--:|
| **Marrow** | 35 | 1 | 0 | 0 | **2,100** | 4.5 | **4** |
| **memex** with embeddings | 35 | 0 | 1 | 0 | 13,700 | 4.2 | 15 |
| **episodic-memory** | 34 | 0 | 1 | 1 | 13,300 | 6.3 | 14 |
| only grep, rg, jq and the like | 34 | 0 | 2 | 0 | 8,500 | 5.9 | 10 |
| **funes** | 33 | 2 | 1 | 0 | 7,500 | 3.7 | 9 |
| **cass**, words only | 31 | 2 | 2 | 1 | 12,200 | 7.2 | 17 |
| **claude-history** with embeddings | 31 | 3 | 2 | 0 | 7,400 | 6.8 | 10 |

Tokens and cents are medians, commands are the mean. With 36 questions, a gap of up to 5 right answers can be chance.

To check the grades, Claude Opus graded the same answers, also without being told which tool was used. It counted 36 right for Marrow, 35 for memex, 34 each for episodic-memory, funes and only grep, 33 for claude-history and 32 for cass.

Claude Haiku 5.5 and Claude Opus 5.6 answered the same questions with Marrow and with funes:

| | Right with Marrow | Right with funes | Tokens read with Marrow | Tokens read with funes |
|---|--:|--:|--:|--:|
| **Haiku 5.5** | 34 | 32 | 2,600 | 6,600 |
| **Sonnet 5.6** | 35 | 33 | 2,100 | 7,500 |
| **Opus 5.6** | 36 | 36 | 1,800 | 7,100 |

Every gap between the two tools is small enough to be chance.

## Single searches, and what each tool can do

Here no agent is involved: each tool gets one search per question, and a script checks what it prints. 240 of the questions are by Hugging Face, who made them to test funes and tuned funes on them. The other 72 are ours, about the same 872 public sessions. Where a cell has two numbers, the second is with embeddings. Bold marks the best in a row.

| | Marrow | [memex](https://github.com/nicosuave/memex) | [funes](https://github.com/huggingface/funes) | [cass](https://github.com/Dicklesworthstone/coding_agent_session_search) | [fast-resume](https://github.com/angristan/fast-resume) | [ccrider](https://github.com/neilberkman/ccrider) | [claude-history](https://github.com/raine/claude-history) | [episodic-memory](https://github.com/obra/episodic-memory) | [Gnosis Marrow](https://github.com/gnosislabstech/marrow) | [deja-vu](https://github.com/vshulcz/deja-vu) | [ctx](https://github.com/ctxrs/ctx) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Version** | 0.5.0, 28 Dec 2026 | 0.41.1, 21 Dec 2026 | 1.15.0, 9 Dec 2026 | 0.12.0, 7 Dec 2026 | 2.17.0, 3 Dec 2026 | 1.31.0, 26 Dec 2026 | 0.1.83, 4 Nov 2026 | 1.6.0, 8 Sep 2026 | no releases; 30 Jul 2026 | 0.26.3, 24 Dec 2026 | 2.7.1, 13 Dec 2026 |
| **Answer on screen, 240 questions** | 50% | 40%; 34% | **75%** | 24%; 38% ⁵ | lists sessions only | 53% | 14%; 29% | 15% | not measured | 21% | 29% |
| **Answer on screen, our 72** | 39% | 31%; 32% | **74%** | 14% | lists sessions only | 36% | 0%; 7% | 14% | not measured | 8% | 12% |
| **Right session first, 240** | 73% | 63%; 65% | **74%** | 61%; 54% ⁵ | 60% | 69% | 28%; 45% | 56% | not measured | 50% | 55% |
| **Right session first, our 72** | 50% | 47%; 58% | **65%** | 35% | 35% | 51% | 19%; 33% | 50% | not measured | 19% | 40% |
| **Right session in the top 5, 240** | 93% | 90%; 89% | **95%** | 83%; 80% ⁵ | 84% | 89% | 55%; 74% | 83% | not measured | 76% | 78% |
| **Right session in the top 5, our 72** | 79% | 78%; **86%** | 82% | 71% | 72% | 81% | 40%; 61% | 68% | not measured | 53% | 57% |
| **Tokens per search, 240** | **800** | 4,140; 3,860 | 4,830 | 860; 2,720 | 880 | 2,110 | 1,420; 1,420 | 990 | not measured | 910 | 2,600 |
| **Agents it reads** | 5 | [19](https://github.com/nicosuave/memex#engine-support) | [5, and more by others](https://github.com/huggingface/funes-integrations) | [37](https://github.com/Dicklesworthstone/coding_agent_session_search#readme) | [14](https://github.com/angristan/fast-resume/blob/master/docs/how-it-works.md) | [8](https://github.com/neilberkman/ccrider#readme), two of them if you turn them on | [4](https://github.com/raine/claude-history#readme) | [5](https://github.com/obra/episodic-memory#readme) | [1, and chat exports](https://github.com/gnosislabstech/marrow#what-it-indexes) | **[55](https://github.com/vshulcz/deja-vu#supported-harnesses)** | [44](https://github.com/ctxrs/ctx/blob/main/docs/providers.md) |
| **Finds other words for the same thing** | no | [optional](https://github.com/nicosuave/memex/blob/main/docs/configuration.md) | [yes](https://github.com/huggingface/funes/blob/main/docs/RATIONALE.md) | [optional](https://github.com/Dicklesworthstone/coding_agent_session_search#readme) ⁵ | no | no | [optional](https://github.com/raine/claude-history#readme) | [yes](https://github.com/obra/episodic-memory#readme) | [yes](https://github.com/gnosislabstech/marrow#how-it-works) | [optional](https://github.com/vshulcz/deja-vu#readme), with an embedding service that you set up | [optional](https://github.com/ctxrs/ctx/blob/main/docs/search.md) |
| **Screen for people, resume a session** | no | yes | no | yes | yes | yes | yes | no | no | yes | no |
| **MCP server** | no | [yes](https://github.com/nicosuave/memex/blob/main/docs/mcp.md) | yes | yes | no | [yes](https://github.com/neilberkman/ccrider#available-tools) | no | [yes](https://github.com/obra/episodic-memory#readme) | [yes](https://github.com/gnosislabstech/marrow#bring-your-own-corpus) | [yes](https://github.com/vshulcz/deja-vu#mcp-tools) | yes |
| **Search only what you typed** | yes | [yes](https://github.com/nicosuave/memex/blob/main/docs/search.md) | [yes](https://github.com/huggingface/funes/blob/main/docs/recall.md) | not found | no | [yes](https://github.com/neilberkman/ccrider#readme) | [yes](https://github.com/raine/claude-history#readme) | not found | not found | yes | no |
| **Finds a session written a moment ago** ⁷ | yes | not with its default setting; yes with `index_freshness = "strict"` | [after its hook has run](https://github.com/huggingface/funes#readme) | [after an update in the background](https://github.com/Dicklesworthstone/coding_agent_session_search#readme) | yes | after `ccrider sync`, which its MCP server runs itself | yes | after a sync, which its hook starts in the background with each new session | not found | yes | after its background program has read it, or with `--refresh wait` |
| **Still there after the transcript is deleted** | yes | [no](https://github.com/nicosuave/memex#quickstart) | [yes](https://github.com/huggingface/funes/blob/main/docs/push.md) | yes | no | [yes](https://github.com/neilberkman/ccrider#readme) | no | yes, it keeps a copy | not found | yes | no |
| **Hides keys and passwords in its index** | yes | [if you turn it on](https://github.com/nicosuave/memex/blob/main/docs/configuration.md#secret-redaction) | [when you publish, or run `funes scrub`](https://github.com/huggingface/funes/blob/main/docs/push.md) | yes, but its copy of the transcripts keeps them | no | no | no | not found | ["privacy pre-scan"](https://github.com/gnosislabstech/marrow#how-it-works) | yes | no |
| **Works without an account or a server** | yes | yes | yes | yes | yes | yes | yes | yes; its summaries use Claude | [no: Postgres and a Voyage key](https://github.com/gnosislabstech/marrow#bring-your-own-corpus) | yes | yes |
| **Windows** | yes ⁶ | yes | yes | yes | no | yes | no | yes | not found | yes | yes |
| **Program size** | 3.0 MB | 73 MB | 194 MB | 76 MB | 15 MB | 25 MB | 19 MB, and 35 MB to run models | 762 MB with its packages, needs Node.js | needs Node.js and Postgres | 26 MB | 191 MB |
| **Licence** | MIT | MIT | Apache-2.0 | [MIT with a rider](https://github.com/Dicklesworthstone/coding_agent_session_search/blob/main/LICENSE) | MIT | MIT | MIT | MIT | Apache-2.0 | MIT | Apache-2.0 |

> Each tool is shown with the way of asking that suits it best: 6 to 12 words for Marrow, memex, cass (joined with `OR`), episodic-memory, fast-resume and ccrider, 2 to 4 words for deja-vu, ctx and claude-history without embeddings. funes got 6 to 12 words on the 240 and whole questions on our 72; claude-history with embeddings the other way round.
>
> With 240 questions, a difference of about 7 points can be chance; with 72, about 12. funes's lead over Marrow in "answer on screen" is far beyond that; its lead in "right session first" on our 72 is a little beyond it. [bench/README.md](../bench/README.md#the-same-amount-of-text) compares the two with the same number of tokens. There funes also got 6 to 12 words on our 72, and showed 69% of the answers.
>
> "Not found" means that we did not find it in the documents. Corrections are welcome.
>
> ⁵ On the 240 only. On our 72 its index with embeddings did not finish.
>
> ⁶ Tested on Windows 11 and on Windows Server 2022 and 2025.
>
> ⁷ Tried with a made-up session for Marrow, memex, fast-resume, ccrider, claude-history, deja-vu and ctx. For funes, cass and episodic-memory it is what their documents say.

[Atuin](https://github.com/atuinsh/atuin), which is best known for searching shell history, can also search agent sessions. We haven't measured it.

[Another tool called Marrow](https://github.com/aryawidjaja/marrow) does something else: it is a memory that agents write notes to and share.
