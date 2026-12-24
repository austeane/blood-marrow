# Marrow

**Fast, small search over everything you and your coding agents said and did in past sessions.**

There are already good tools for this. Marrow is much faster and smaller, searching 50k transcripts in 0.12 seconds.

Ask your agent, and find out in just a couple of minutes: `Try https://github.com/austeane/blood-marrow and help me decide if this tool is worth me using`.

**Our bet is that searching by meaning matters less as models get smarter.** All the best search tools have at least optional embeddings, so that a search for "flaky test" can also find "fails now and then".\
Models are smart enough to search for a variety of words, and Marrow is fast enough that searching for more terms doesn't matter.\
From our testing, agents with Marrow are certainly no less accurate, and are much more quick and token-efficient.

## How it compares

| | Right, of 80 | Tokens per answer | Search time | Index size | Time to build index | Program size |
|---|--:|--:|--:|--:|--:|--:|
| **Marrow** | **76** | **6,300** | **0.12 s** | **2.2 GB** | **22–69 s** | **2.3 MB** |
| [funes](https://github.com/huggingface/funes) | **76** | 16,900 | 4.4 s | 23 GB | 5.6 h | 194 MB |
| [cass](https://github.com/Dicklesworthstone/coding_agent_session_search) ³ | 75 | 23,100 | 0.81 s | 29 GB | 44 min | 76 MB |
| no search tool, only grep, rg and jq | 75 | 18,200 | 11 s | none | none | none |
| [episodic-memory](https://github.com/obra/episodic-memory) ² | 74 | 24,100 | 1.3 s | 15 GB | 3 h 25 min | 762 MB |
| [memex](https://github.com/nicosuave/memex) ¹ | 73 | 19,300 | 0.47 s | 8.4 GB | 1.5–3.5 min | 73 MB |
| [claude-history](https://github.com/raine/claude-history) ¹ | 71 | 15,200 | 7.2 s | 3.9 GB | 2.5–4.5 min | 19 MB |

¹ With embeddings for the answers and tokens, without them for time and size. Embeddings for a history this large take hours to build. ² The agent read the sessions itself, as with the other tools. episodic-memory advises having a smaller agent read them and sum them up, which may take fewer tokens. ³ Searching by words only. Time and index size are from version 0.11.0, because 0.12.0 was much slower at making its index on this Mac.

**Right answers and tokens:** Claude Opus 5.6 answered 80 questions about 872 public sessions, with one tool at a time. They are the kind of question people really ask weeks later: half remembered, spread over several sessions, or about something that changed since. A model this good finds the answer with any of them, and the gaps are small enough to be chance. Tokens are what the agent read from the tool for a typical question. At list prices, an answer cost 14 cents on average with Marrow and 36 to 59 cents with the others.

**With other models:** weaker models get fewer answers right with every tool, and the tool matters more to them. With the four older or smaller ones (Haiku 4.5, Opus 4.5, Sonnet 4.6 and Haiku 5.5), funes did best, 2 to 7 answers ahead of Marrow. With Sonnet 5.6 and Opus 5.6, the tools are close together.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/models-dark.svg">
  <img alt="Share of the 80 questions answered right, by model and tool. With Haiku 4.5 it ranges from 8 to 38 of 80, with Opus 5.6 from 71 to 76. All numbers are in docs/comparison.md." src="docs/models-light.svg">
</picture>

**Time and size:** one person's 50,909 transcripts, 10 GB, on an Apple M4 Max. The transcripts were restored from Marrow's index, because many of the originals are gone, so long tool results in them are shortened. Every tool read the same files. The search times are medians of 30 searches from the command line, each with starting the program, made in turns while the Mac did little else. The indexes were built while it was also doing other work.

**In everyday use:** Opus also answered 60 questions from searches that the same person's agents had really made in that large history. Marrow got 51 right, only grep 53, funes and memex 52, cass 50, claude-history 46 and episodic-memory 45. An answer took 10,000 tokens with Marrow and 19,000 to 32,000 with the others.

With funes, a single search shows the answer more often than with Marrow (75% against 48% of 240 questions). With Marrow, the agent more often searches again or opens the session.

Marrow's author had the questions written and ran every tool. See [all results](docs/comparison.md) and [how to repeat them](bench/README.md); only the parts on the private history can't be repeated.

| | Marrow | memex | funes | cass | claude-history | episodic-memory |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Agents it reads | 3 | 19 | 5+ | 37 | 4 | 5 |
| Searches by meaning | – | optional | ✓ | optional | optional | ✓ |
| Screen for browsing | – | ✓ | – | ✓ | ✓ | – |
| MCP server | – | ✓ | ✓ | ✓ | – | ✓ |
| Filter: what you typed | ✓ | ✓ | ✓ | – | ✓ | – |
| Finds new messages | ✓ ⁴ | soon after, or at once if set | with hook | soon after | ✓ | with hook |
| Keeps deleted sessions | ✓ | – | ✓ | ✓ | – | ✓ |
| Hides keys in its index | ✓ | optional | – | ✓ ⁵ | – | – |
| Windows | ✓ | ✓ | ✓ | ✓ | – | ✓ |

⁴ Codex's sandbox needs [one setting](docs/guide.md#questions) for this. ⁵ Its copy of the transcripts still holds them.

Marrow reads Claude Code, Codex and agy (Google's Antigravity command line). A dash means no, or that we found nothing about it in the tool's documents. Corrections are welcome.

## What it looks like

You ask your agent, "What did we decide about webhook retries?" The agent runs:

```
$ marrow webhook retry policy payment failed backoff decided
1. 1f0c9a52 Payment webhook retries (shop, Claude, 20 Dec 08:04)
  1 you: The payment webhook fails after three tries, make the retry back off
  2 agent: I changed the webhook retry policy to exponential backoff with a cap of one hour. Payment events now retry eight times.
```

`1f0c9a52` is the session and `2` is a line in it. `marrow show 1f0c9a52 2` prints that text, with what came before and after.

## Install

**Let your agent do it.** Paste this into Claude Code, Codex or agy:

```text
Install Marrow as described in https://github.com/austeane/blood-marrow, run `marrow setup`, then use it to tell me what I worked on this week.
```

**Or do it yourself.** With Homebrew, on a Mac or on Linux:

```bash
brew install austeane/tap/blood-marrow
marrow setup
```

Without Homebrew:

```bash
curl -fsSL https://raw.githubusercontent.com/austeane/blood-marrow/main/install.sh -o install-marrow.sh
sh install-marrow.sh
```

On Windows, in PowerShell:

```powershell
curl.exe -fsSL https://raw.githubusercontent.com/austeane/blood-marrow/main/install.ps1 -o install-marrow.ps1
powershell -ExecutionPolicy Bypass -File install-marrow.ps1
```

`marrow setup`, which both scripts run for you, adds a skill that tells your agents when and how to search. To check that it works, run `marrow list`. The first run reads all your transcripts. That took up to about a minute for 10 GB on an M4 Max, and can take several on a slower computer. Codex runs commands in a sandbox, so it needs [one setting](docs/guide.md#questions) before it can read the newest messages.

Marrow runs on Macs with Apple silicon (macOS 15 or later), on Linux (x86-64 or arm64) and on 64-bit Windows 10 and 11. [More about installing](docs/install.md): updates, plugins, other agents, and what goes where.

## Use it

```bash
marrow webhook retry policy payment failed backoff   # find sessions; 6 to 12 words work best
marrow page wording headings tone short plain --mine # only what you typed
marrow docker volumes prune disk full --commands     # only commands and other tool calls
marrow show 1f0c9a52                                 # each request in a session and its answer
marrow list --project shop --since 3w                # recent sessions
marrow again                                         # what your agents keep looking up
marrow forget 1f0c9a52                               # what would leave the index; --yes takes it out for good
```

`marrow help` lists everything.

## Good to know

- **It finds words, not meanings.** Not every word has to fit, so your agent can try several names for a thing at once.
- **It keeps all that you and your agent wrote,** but only the start, the end and a few telling lines of what a tool printed. That makes the index small, and text from the middle of a long log can't be found.
- **It searches all your projects at once,** so an agent in one project can find text from another. The guide says [how to leave one out](docs/guide.md#leave-a-project-out).
- **Your index can outlive your transcripts.** Claude Code deletes them after 30 days unless you change that. `marrow forget ID --yes` takes a session out and keeps it out.
- **It hides what looks like a key or a password,** but it can't find every one. Treat the index in `~/.marrow` as you treat the transcripts.

The [guide](docs/guide.md) has the rest: settings, privacy, how it works, and answers to common questions.

## Build it yourself

Marrow is written in [Blood](https://github.com/anomalyco/blood) 0.0.19 and uses only its standard library. [CONTRIBUTING.md](CONTRIBUTING.md) says how to build and test it.

[MIT license](LICENSE)
