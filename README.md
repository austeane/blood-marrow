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
| **Marrow** | **76** | **6,300** | **0.12 s** | 2.2 GB | **22–69 s** | **2.3 MB** |
| [funes](https://github.com/huggingface/funes) | **76** | 16,900 | 4.4 s | 23 GB | 5.6 h | 194 MB |
| [ctx](https://github.com/ctxrs/ctx) | **76** | 17,800 | 0.18 s | 20 GB | 9 min | 191 MB |
| [cass](https://github.com/Dicklesworthstone/coding_agent_session_search) ³ | 75 | 23,100 | 0.81 s | 29 GB | 44 min | 76 MB |
| no search tool, only grep, rg and jq | 75 | 18,200 | 11 s | none | none | none |
| [episodic-memory](https://github.com/obra/episodic-memory) ² | 74 | 24,100 | 1.3 s | 15 GB | 3 h 25 min | 762 MB |
| [memex](https://github.com/nicosuave/memex) ¹ | 73 | 19,300 | 0.47 s | 8.4 GB | 1.5–3.5 min | 73 MB |
| [deja-vu](https://github.com/vshulcz/deja-vu) | 71 | 11,900 | 1.8 s | **1.4 GB** | 4.6 min | 26 MB |
| [claude-history](https://github.com/raine/claude-history) ¹ | 71 | 15,200 | 7.2 s | 3.9 GB | 2.5–4.5 min | 19 MB |

¹ With embeddings for answers and tokens, without them for time and size (building embeddings for a history this large takes hours). ² The agent read the sessions directly, as with the other tools. episodic-memory recommends having a smaller agent read and summarize them, which may take fewer tokens. ³ Keyword search only. Time and index size are from version 0.11.0, because 0.12.0 was much slower to index on this Mac.

**How we measured:** Claude Opus 5.6 answered 80 questions about 872 public sessions, one tool at a time. The gaps in right answers are small enough to be chance. Tokens are what the agent read from the tool on the median question. At list prices, answers averaged 14 cents with Marrow and 29 to 59 cents with the others.

Time and size are from one person's 50,909 transcripts (10 GB) on an Apple M4 Max. Many of the originals are gone, so the transcripts were restored from Marrow's index with long tool outputs truncated; every tool read the same files. ctx and deja-vu were timed later the same day, when the Mac was somewhat busier.

Marrow's author had the questions written and ran every tool. See [all results](docs/comparison.md) and [how to repeat them](bench/README.md) (everything except the tests on the private transcripts).

### Accuracy vs. cost

Each line connects Haiku 5.5, Sonnet 5.6 and Opus 5.6 for one tool. The pale band is the frontier, where nothing else is both cheaper and more accurate. Three of its four points are Marrow; the fourth is funes.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/chart-cost-dark.svg">
  <img alt="Accuracy on 80 questions vs. cost per answer, one line per tool. With Opus 5.6, Marrow gets 95 percent right for 14 cents; the other tools get 89 to 95 percent right for 29 to 59 cents." src="docs/chart-cost-light.svg" width="720">
</picture>

### Search speed vs. index size

50,909 transcripts (10 GB), more than half of them written by subagents. deja-vu skips those unless you turn them on. With them, its index is 2.2 GB, the same as Marrow's.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/chart-speed-dark.svg">
  <img alt="Searches per minute vs. index size, one point per tool. Marrow runs about 500 searches a minute with a 2.2 GB index, ctx about 330 with 20 GB, and memex about 130 with 8.4 GB." src="docs/chart-speed-light.svg" width="720">
</picture>

### Accuracy vs. tokens read

The same three models, one line per tool. Every point on the frontier is Marrow.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/chart-tokens-dark.svg">
  <img alt="Accuracy on 80 questions vs. tokens read per answer, one line per tool. With Opus 5.6, Marrow gets 95 percent right with 6,300 tokens; the other tools read 11,900 to 24,100." src="docs/chart-tokens-light.svg" width="720">
</picture>

**Other models:** Weaker models do worse with every tool. On the four older or smaller ones (Haiku 4.5, Opus 4.5, Sonnet 4.6 and Haiku 5.5), funes did best, 2 to 7 answers ahead of Marrow; on Sonnet 5.6 and Opus 5.6, the tools are close. In a separate test without an agent, on 240 questions by Hugging Face, who make funes, one funes search shows the answer 75% of the time vs. 48% for Marrow. With Marrow, the agent more often searches again or opens the session.

**Everyday use:** Opus also answered 60 questions taken from real searches that agents had made in the 50,909 transcripts. Marrow got 51 right, ctx and grep alone 53, funes and memex 52, cass 50, deja-vu 48, claude-history 46 and episodic-memory 45. Answers took 10,000 tokens with Marrow and 15,000 to 32,000 with the others.

| | Marrow | memex | funes | cass | claude-history | episodic-memory | deja-vu | ctx |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Agents it reads | 3 | 19 | 5+ | 37 | 4 | 5 | 55 | 44 |
| Searches by meaning | – | optional | ✓ | optional | optional | ✓ | optional | optional |
| Screen for browsing | – | ✓ | – | ✓ | ✓ | – | ✓ | – |
| MCP server | – | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ |
| Filter: what you typed | ✓ | ✓ | ✓ | – | ✓ | – | ✓ | – |
| Finds new messages | ✓ ⁴ | soon after, or at once if set | with hook | soon after | ✓ | with hook | ✓ | soon after |
| Keeps deleted sessions | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | – |
| Hides API keys in its index | ✓ | optional | – | ✓ ⁵ | – | – | ✓ | – |
| Windows | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ |

⁴ Codex's sandbox needs [one setting](docs/guide.md#questions) for this. ⁵ Its copy of the transcripts still contains them.

Marrow reads Claude Code, Codex and agy (Google's Antigravity CLI). Your agent runs it as a command, so it has no MCP server. A dash means no, or nothing in the docs about it. Corrections are welcome.

## What it looks like

You ask your agent, "What did we decide about webhook retries?" The agent runs:

```
$ marrow webhook retry policy payment failed backoff decided
1. 1f0c9a52 Payment webhook retries (shop, Claude, 20 Dec 08:04)
  1 you: The payment webhook fails after three tries, make the retry back off
  2 agent: I changed the webhook retry policy to exponential backoff with a cap of one hour. Payment events now retry eight times.
```

`1f0c9a52` is the session ID and `2` is a line in it. `marrow show 1f0c9a52 2` prints that line with surrounding context.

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

- **It searches by keyword.** Not every word has to match, so your agent can try several terms at once.
- **It keeps everything you and your agent wrote,** but only the start, end and a few key lines of tool output. Text from the middle of a long log can't be found.
- **It searches all your projects at once,** so an agent in one project can find text from another. The guide says [how to leave one out](docs/guide.md#leave-a-project-out).
- **Your index can outlive your transcripts.** Claude Code deletes them after 30 days unless you change that. `marrow forget ID --yes` takes a session out and keeps it out.
- **It redacts what looks like a key or password,** but can't catch everything. Treat the index in `~/.marrow` the same way you treat your transcripts.

The [guide](docs/guide.md) has the rest: settings, privacy, how it works, and answers to common questions.

## Build it yourself

Marrow is written in [Blood](https://github.com/anomalyco/blood) 0.0.19, a new programming language, and uses only its standard library. [CONTRIBUTING.md](CONTRIBUTING.md) says how to build and test it.

[MIT license](LICENSE)
