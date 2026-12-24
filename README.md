# Marrow

**Fast, small search over everything you and your coding agents said and did in past sessions.**

There are already good tools for this. Marrow is worth a look because it is much faster and smaller. On 50,909 transcripts (10 GB), a search takes 0.12 seconds, and the index takes 2.2 GB and is built in about a minute. The program is one 2.3 MB file. Your agent also reads less: about 2,100 tokens per answer, against 7,400 or more with the other tools we tried.

**Our bet is that searching by meaning matters less as models get smarter.** Several of the other tools use embeddings, so that a search for "flaky test" can also find "fails now and then". Marrow only matches words, because a good model already knows the other names for a thing. It puts several of them into one search, and searches again if the results look wrong. In our test, agents with Marrow got as many answers right as agents with the tools that search by meaning. Doing without embeddings also keeps Marrow small: there is no model to download, and reading in a long history doesn't take hours.

Marrow reads the transcripts that Claude Code, Codex and agy (Google's Antigravity command line) already keep on your computer. It makes no network connections, and nothing runs in the background.

## How it compares

| | Right, of 36 | Tokens per answer | Search time | Index size | Time to build index |
|---|--:|--:|--:|--:|--:|
| **Marrow** | 35 | **2,100** | **0.12 s** | **2.2 GB** | **0.5–1 min** |
| [memex](https://github.com/nicosuave/memex) ¹ | 35 | 13,700 | 0.47 s | 8.4 GB | 1.5–3.5 min |
| [episodic-memory](https://github.com/obra/episodic-memory) ² | 34 | 13,300 | 1.6 s | 15 GB | 3 h 25 min |
| only grep, rg, jq | 34 | 8,500 | 17 s | none | none |
| [funes](https://github.com/huggingface/funes) | 33 | 7,500 | 4.4 s | 23 GB | 5.6 h |
| [cass](https://github.com/Dicklesworthstone/coding_agent_session_search) | 31 | 12,200 | 0.94 s | 29 GB | 44 min |
| [claude-history](https://github.com/raine/claude-history) ¹ | 31 | 7,400 | 7.2 s | 3.9 GB | 2.5–4.5 min |

**Right answers and tokens:** Claude Sonnet answered 36 questions about 872 public sessions, with one tool at a time. All of the tools did well: with so few questions, a gap of up to 5 right answers can be chance. Tokens are what the agent read from the tool for a typical question. At list prices, a typical answer cost about 4 cents with Marrow and 9 to 17 cents with the others. **Time and size:** one person's 50,909 transcripts, 10 GB, on an Apple M4 Max. Marrow, memex and funes were timed while the Mac was quieter than for the others.

With funes, a single search shows the answer more often than with Marrow (75% against 48% of 240 questions). With Marrow, the agent more often searches again or opens the session.

Marrow's author wrote the 36 questions and ran every tool. See [all results](docs/comparison.md) and [how to repeat them](bench/README.md); only the part on the private history can't be repeated.

| | Marrow | memex | funes | cass | claude-history | episodic-memory |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Agents it reads | 3 | 19 | 5+ | 37 | 4 | 5 |
| Searches by meaning | – | optional | ✓ | optional | optional | ✓ |
| Screen for browsing | – | ✓ | – | ✓ | ✓ | – |
| MCP server | – | ✓ | ✓ | ✓ | – | ✓ |
| Filter: what you typed | ✓ | ✓ | ✓ | – | ✓ | – |
| Finds new messages | ✓ ³ | optional | with hook | soon after | ✓ | with hook |
| Keeps deleted sessions | ✓ | – | ✓ | ✓ | – | ✓ |
| Hides keys in its index | ✓ | optional | – | ✓ ⁴ | – | – |
| Windows | ✓ | ✓ | ✓ | ✓ | – | ✓ |
| Program size | 2.3 MB | 73 MB | 194 MB | 76 MB | 19 MB | 762 MB |

¹ Two setups: with embeddings for the answers and tokens, without them for time and size. Embeddings for a history this large take hours to build. ² The agent read the sessions itself, as with the other tools. episodic-memory advises having a smaller agent read them and sum them up, which may take fewer tokens. ³ Codex's sandbox needs [one setting](docs/guide.md#questions) for this. ⁴ Its copy of the transcripts still holds them.

A dash means no, or that we found nothing about it in the tool's documents. Corrections are welcome.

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
curl -fsSLO https://raw.githubusercontent.com/austeane/blood-marrow/main/install.sh
sh install.sh
```

On Windows, in PowerShell:

```powershell
curl.exe -fsSLO https://raw.githubusercontent.com/austeane/blood-marrow/main/install.ps1
powershell -ExecutionPolicy Bypass -File install.ps1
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
