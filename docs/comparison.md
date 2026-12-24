# Compared in detail

The short version is in the [README](../README.md#how-it-compares), and [bench/README.md](../bench/README.md) says how to repeat all of it.

## On a large history

One person's 17 months of sessions: 50,909 transcripts, 10 GB. The 30 questions come from the same history.

| | Time to build index, size | Search time: median, slowest tenth | Memory for a search | Right session first, of 30 | In the top 5 |
|---|---|---|---|---|---|
| **Marrow** | **22 to 69 s, 2.2 GB** | **0.12 s, 0.13 s** | 173 MB | **18** | 25 |
| **memex**, words only | 1.5 to 3.5 min, 8.4 GB ¹ | 0.47 s, 0.55 s | **15 MB** | 14 | 22 |
| **cass** 0.11.0, words only | about 44 min ², 29 GB | 0.9 s, 2.3 s | 436 MB | 10 | 18 |
| **episodic-memory** 1.6.0 | 3 h 25 min, 15 GB | 1.6 s, 2.5 s | 260 MB | 11 (7 with words) | 16 (12 with words) |
| **funes** 1.15.0 | 5.6 h ⁴, 23 GB | 4.4 s, 4.8 s | 3.2 GB | 6 (3 with words) | **27** (25 with words) |
| **claude-history**, words only | 2.5 to 4.5 min, 3.9 GB | 7.2 s, 9.9 s | 6.2 GB | 6 | 12 (7 with all words) |
| **ripgrep**, once per word, sorted by a script | none | 17 s, 27 s | 100 MB | 1 | 5 |
| **memex** with embeddings | 2.5 to 3 hours, 10 to 13 GB ³ | not measured | | | |
| **claude-history** with embeddings | 40 to 70 hours of processor time, 5 GB ³ | not measured | | | |

funes put the right session in the top 5 most often. It also showed the answer itself most often: in 26 of the 30 searches, against 16 for Marrow and 6 for memex. For that it printed about 6,000 tokens per search, Marrow 800 and memex 4,400.

"Memory for a search" is the most the program needed for itself. Parts of an index file that the system keeps in memory while they are read don't count, because the system can drop them at any time.

Read the last two columns with care: Marrow was developed on this history and on questions like these. These 30 were kept out of its tuning, but their total score was seen. The tables on public sessions are the fair test of finding things; this one is about speed and size.

episodic-memory was read in with its `sync` command. Its other command, `index --cleanup`, ran out of memory at Node's default limit on this history.

cass 0.12.0 stored 0.5 to 6 transcripts a second on this Mac, 0.11.0 about 14 on the public sessions and 27 on the large history, so the large history was read with 0.11.0.

> The large history is private and can't be shared. All of it ran on one Apple M4 Max, on 23 December 2026, while the Mac was also doing other work.
>
> **How it was timed:** Marrow, memex and funes took turns in one run, late in the evening, when the Mac was quieter. The processor was 72% idle while they ran (median, with their own work counted as busy), and the load was about 5 to 8 on 16 cores. The other tools were timed earlier the same day, while the Mac was busier: the load was about 10 for cass and claude-history, 17 for ripgrep and 20 for episodic-memory. This may favour Marrow, memex and funes. In the earlier run with cass and claude-history, memex took 0.44 s and an older build of Marrow 0.45 s.
>
> Every tool got the same search words. claude-history found more with only four of them. episodic-memory and funes also got whole questions, which were written afterwards from the search words, without looking at the answers. Their times are from the whole questions.
>
> ¹ After its index command has ended, memex merges the index in the background. The folder grew to 16 GB, and hours later it still held 15 GB.
>
> ² The Mac slept during this run; that time is subtracted. All transcripts were stored after 31 minutes, and the word index took 13 more. This is without cass's copy of the transcripts, which would take another 10 GB.
>
> ³ Estimated from 2% of the sessions.
>
> ⁴ funes read the history in parts, with pauses between them, to save disk space. The 5.6 hours are all parts together, without the pauses. They include 39 minutes in which we had funes compact its index.

## Agents with each tool

A Claude Sonnet agent answered 36 questions about 872 public sessions, with one tool at a time and that tool's own guide. A separate Sonnet session graded the answers without being told which tool was used.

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

## Single searches, and what each tool can do

240 of these questions are by Hugging Face, who made them to test funes and tuned funes on them. The other 72 are ours. Where a cell has two numbers, the second is with embeddings. Bold marks the best in a row.

| | Marrow | [memex](https://github.com/nicosuave/memex) | [funes](https://github.com/huggingface/funes) | [cass](https://github.com/Dicklesworthstone/coding_agent_session_search) | [fast-resume](https://github.com/angristan/fast-resume) | [ccrider](https://github.com/neilberkman/ccrider) | [claude-history](https://github.com/raine/claude-history) | [episodic-memory](https://github.com/obra/episodic-memory) | [Gnosis Marrow](https://github.com/gnosislabstech/marrow) |
|---|---|---|---|---|---|---|---|---|---|
| **Version** | 0.1.0 | 0.41.1, 21 Dec 2026 | 1.15.0, 9 Dec 2026 | 0.12.0, 7 Dec 2026 | 2.17.0, 3 Dec 2026 | 1.23.1, 19 Dec 2026 | 0.1.83, 4 Nov 2026 | 1.6.0, 8 Sep 2026 | no releases; 30 Jul 2026 |
| **Answer on screen, 240 questions** | 48% | 40%; 34% | **75%** | 24%; 38% ⁵ | lists sessions only | 36% | 14%; 29% | 15% | not measured |
| **Answer on screen, our 72** | 33% | 31%; 32% | **74%** | 14% | lists sessions only | 8% | 0%; 7% | 14% | not measured |
| **Right session first, 240** | 72% | 63%; 65% | **74%** | 61%; 54% ⁵ | 60% | 45% | 28%; 45% | 56% | not measured |
| **Right session first, our 72** | 51% | 47%; 58% | **65%** | 35% | 35% | 21% | 19%; 33% | 50% | not measured |
| **Right session in the top 5, 240** | 93% | 90%; 89% | **95%** | 83%; 80% ⁵ | 84% | 65% | 55%; 74% | 83% | not measured |
| **Right session in the top 5, our 72** | 78% | 78%; **86%** | 82% | 71% | 72% | 39% | 40%; 61% | 68% | not measured |
| **Tokens per search, 240** | 790 | 4,140; 3,860 | 4,830 | 860; 2,720 | 880 | **380** | 1,420; 1,420 | 990 | not measured |
| **Agents it reads** | 3 | [19](https://github.com/nicosuave/memex#engine-support) | [5, and more by others](https://github.com/huggingface/funes-integrations) | **[37](https://github.com/Dicklesworthstone/coding_agent_session_search#readme)** | [14](https://github.com/angristan/fast-resume/blob/master/docs/how-it-works.md) | [7](https://github.com/neilberkman/ccrider#readme) | [4](https://github.com/raine/claude-history#readme) | [5](https://github.com/obra/episodic-memory#readme) | [1, and chat exports](https://github.com/gnosislabstech/marrow#what-it-indexes) |
| **Finds other words for the same thing** | no | [optional](https://github.com/nicosuave/memex/blob/main/docs/configuration.md) | [yes](https://github.com/huggingface/funes/blob/main/docs/RATIONALE.md) | [optional](https://github.com/Dicklesworthstone/coding_agent_session_search#readme) ⁵ | no | no | [optional](https://github.com/raine/claude-history#readme) | [yes](https://github.com/obra/episodic-memory#readme) | [yes](https://github.com/gnosislabstech/marrow#how-it-works) |
| **Screen for people, resume a session** | no | yes | no | yes | yes | yes | yes | no | no |
| **MCP server** | no | [yes](https://github.com/nicosuave/memex/blob/main/docs/mcp.md) | yes | yes | no | [yes](https://github.com/neilberkman/ccrider#available-tools) | no | [yes](https://github.com/obra/episodic-memory#readme) | [yes](https://github.com/gnosislabstech/marrow#bring-your-own-corpus) |
| **Search only what you typed** | yes | [yes](https://github.com/nicosuave/memex/blob/main/docs/search.md) | [yes](https://github.com/huggingface/funes/blob/main/docs/recall.md) | not found | no | [yes](https://github.com/neilberkman/ccrider#readme) | [yes](https://github.com/raine/claude-history#readme) | not found | not found |
| **Finds a session written a moment ago** ⁷ | yes | not with its default setting; yes with `index_freshness = "strict"` | [after its hook has run](https://github.com/huggingface/funes#readme) | [after an update in the background](https://github.com/Dicklesworthstone/coding_agent_session_search#readme) | yes | after `ccrider sync`, which its MCP server runs itself | yes | after a sync, which its hook starts in the background with each new session | not found |
| **Still there after the transcript is deleted** | yes | [no](https://github.com/nicosuave/memex#quickstart) | [yes](https://github.com/huggingface/funes/blob/main/docs/push.md) | yes | no | [yes](https://github.com/neilberkman/ccrider#readme) | no | yes, it keeps a copy | not found |
| **Hides keys and passwords in its index** | yes | [if you turn it on](https://github.com/nicosuave/memex/blob/main/docs/configuration.md#secret-redaction) | [only when you publish](https://github.com/huggingface/funes/blob/main/docs/push.md) | yes, but its copy of the transcripts keeps them | no | no | no | not found | ["privacy pre-scan"](https://github.com/gnosislabstech/marrow#how-it-works) |
| **Works without an account or a server** | yes | yes | yes | yes | yes | yes | yes | yes; its summaries use Claude | [no: Postgres and a Voyage key](https://github.com/gnosislabstech/marrow#bring-your-own-corpus) |
| **Windows** | yes ⁶ | yes | yes | yes | no | yes | no | yes | not found |
| **Program size** | 2.3 MB | 73 MB | 194 MB | 76 MB | 15 MB | 25 MB | 19 MB, and 35 MB to run models | 762 MB with its packages, needs Node.js | needs Node.js and Postgres |
| **Licence** | MIT | MIT | Apache-2.0 | [MIT with a rider](https://github.com/Dicklesworthstone/coding_agent_session_search/blob/main/LICENSE) | MIT | MIT | MIT | MIT | Apache-2.0 |

> Each tool is shown with the way of asking that suits it best: 6 to 12 words for Marrow, memex, cass (joined with `OR`), episodic-memory and fast-resume, 2 to 4 words for ccrider and for claude-history without embeddings. funes got 6 to 12 words on the 240 and whole questions on our 72; claude-history with embeddings the other way round.
>
> With 240 questions, a difference of about 7 points can be chance; with 72, about 12. funes's lead over Marrow in "answer on screen" is far beyond that; its lead in "right session first" on our 72 is at the edge of it.
>
> "Not found" means that we did not find it in the documents. Corrections are welcome.
>
> ⁵ On the 240 only. On our 72 its index with embeddings did not finish.
>
> ⁶ Tested on Windows 11 and on Windows Server 2022 and 2025.
>
> ⁷ Tried with a made-up session for Marrow, memex, fast-resume, ccrider and claude-history. For funes, cass and episodic-memory it is what their documents say.

[Another tool called Marrow](https://github.com/aryawidjaja/marrow) does something else: it is a memory that agents write notes to and share.
