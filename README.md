# Marrow

**Frontier session search for frontier agents**

Unreasonably fast search over everything you and your coding agents have said and done, in unreasonably few tokens, on unreasonably small disk space. MIT licensed.

Ask your agent if Marrow is right for you!

```text
Try https://github.com/austeane/blood-marrow
and tell me if it's an upgrade over how you search past sessions now.
```

<a href="docs/benchmarks.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/chart-top-tokens-dark.svg"><img alt="Accuracy vs. tokens read: accuracy on 80 questions vs. tokens read per answer, one line per tool. Marrow reads the fewest tokens with every model." src="docs/chart-top-tokens-light.svg" width="49%"></picture></a> <a href="docs/benchmarks.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/chart-top-speed-dark.svg"><img alt="Search speed vs. index size: searches per minute vs. index size, one point per tool. Marrow runs 500 searches a minute with a 2.2 GB index, ctx about 330 with 20 GB, and every other tool fewer than 130." src="docs/chart-top-speed-light.svg" width="49%"></picture></a>

Left: Claude answering 80 questions about past sessions, one line per tool. Right: searching my own 50k transcripts.

**Our bet is that searching by meaning matters less as models get smarter.** All the best search tools have at least optional embeddings, so that a search for "flaky test" can also find "fails now and then".\
Models are now smart enough to search for what they need, and Marrow is so fast they can search iteratively, getting the right results quickly.

The claim is not: "Marrow makes your agent better at finding things than other tools"

The claim is that with frontier models: "Marrow is faster and more efficient, without being worse".

https://github.com/user-attachments/assets/b488e310-0d0b-4f8f-8124-194066891e87

## Early Benchmarks

| | Right, of 80 | Tokens per answer | Search time | Index size | Time to build index | Program size |
|---|--:|--:|--:|--:|--:|--:|
| **Marrow** | **76** | **5,300** | **0.12 s** | 2.2 GB | **22–69 s** | **3.0 MB** |
| [funes](https://github.com/huggingface/funes) | **76** | 16,900 | 4.4 s | 23 GB | 5.6 h | 194 MB |
| [ctx](https://github.com/ctxrs/ctx) | **76** | 17,800 | 0.18 s | 20 GB | 9 min | 191 MB |
| [cass](https://github.com/Dicklesworthstone/coding_agent_session_search) ³ | 75 | 23,100 | 0.81 s | 29 GB | 44 min | 76 MB |
| no search tool, only grep, rg and jq | 75 | 18,200 | 11 s | none | none | none |
| [episodic-memory](https://github.com/obra/episodic-memory) ² | 74 | 24,100 | 1.3 s | 15 GB | 3 h 25 min | 762 MB |
| [memex](https://github.com/nicosuave/memex) ¹ | 73 | 19,300 | 0.47 s | 8.4 GB | 1.5–3.5 min | 73 MB |
| [deja-vu](https://github.com/vshulcz/deja-vu) | 71 | 11,900 | 1.8 s | **1.4 GB** | 4.6 min | 26 MB |
| [claude-history](https://github.com/raine/claude-history) ¹ | 71 | 15,200 | 7.2 s | 3.9 GB | 2.5–4.5 min | 19 MB |

Answers and tokens: Claude Opus 5.6 on 80 questions about 872 public sessions. Times and sizes: my own 24,825 sessions (50,909 transcripts, 10 GB) on an M4 Max.

Please run your own benchmarks! These are on a mix of public sessions, and my own 50k transcripts, and need further benchmarking on more data. If you or your agent finds friction or poor performance with Marrow, please submit an issue with benchmarking results, ideally reproducible without private data.

I did my best to give each tool a fair evaluation, but very much accept corrections. Please see here [how to reproduce on public data](bench/README.md).

¹ With embeddings for answers and tokens, without them for time and size (building embeddings for a history this large takes hours). ² The agent read the sessions directly, as with the other tools. episodic-memory recommends having a smaller agent read and summarize them, which may take fewer tokens. ³ Keyword search only. Time and index size are from version 0.11.0, because 0.12.0 was much slower to index on this Mac.

More details in [benchmarks.md](docs/benchmarks.md).

| | Marrow | memex | funes | cass | claude-history | episodic-memory | deja-vu | ctx |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Searches by meaning | – | optional | ✓ | optional | optional | ✓ | optional | optional |
| Screen for browsing | – | ✓ | – | ✓ | ✓ | – | ✓ | – |
| MCP server | – | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ |
| Filter: what you typed | ✓ | ✓ | ✓ | – | ✓ | – | ✓ | – |
| Agents it reads | 5 | 19 | 5+ | 37 | 4 | 5 | 55 | 44 |
| Finds new messages | ✓ ⁴ | soon after, or at once if set | with hook | soon after | ✓ | with hook | ✓ | soon after |
| Keeps deleted sessions | ✓ | – | ✓ | ✓ | – | ✓ | ✓ | – |
| Hides API keys in its index | ✓ | optional | – | ✓ ⁵ | – | – | ✓ | – |
| Windows | ✓ | ✓ | ✓ | ✓ | – | ✓ | ✓ | ✓ |

⁴ Codex's sandbox needs [one setting](docs/guide.md#questions) for this. ⁵ Its copy of the transcripts still contains them.

Marrow reads Claude Code, Codex, agy (Google's Antigravity CLI), Pi and DeepSeek Harness (DSH). Your agent runs it as a command, so it has no MCP server.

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

**Let your agent do it.** Paste this into Claude Code, Codex, agy, Pi or DSH:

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

`marrow setup`, which both scripts run for you, adds a skill that tells your agents when and how to search. To check that it works, run `marrow list`. If your terminal can't find it, do what the script said about `PATH` and open a new terminal. The first run reads all your transcripts. That took up to about a minute for 10 GB on an M4 Max, and can take several on a slower computer. Codex runs commands in a sandbox, so it needs [one setting](docs/guide.md#questions) before it can read the newest messages.

Marrow runs on Macs with Apple silicon (macOS 15 or later), on Linux (x86-64 or arm64) and on Windows 10 and 11 (x86-64). [More about installing](docs/install.md): updates, plugins, other agents, and what goes where.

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

## The "reason" in unreasonably fast

Marrow's own tricks:

- **It only looks at what changed.** Marrow remembers the date of every folder and the size of every transcript. Before a search, it opens only the folders with something new and reads only the new part of a transcript. On 50,000 transcripts in 15,000 folders, remembering the folders cut that check from 190 ms to 15 ms.
- **It ranks before it unpacks.** The index lists which messages hold each word. Up to eight cores score the matches from those lists while the text stays compressed. Then Marrow unpacks the text of only the 60 or so best candidates, to see whether your words stand close together.
- **It prints little.** All the results of a search share about 2,500 bytes of excerpts. The best match gets the most room, weak ones get only a title, and repeated text is printed once. That comes to about 670 tokens per search on average.
- **It leaves out its own searches.** Agents look for the same things again and again. Marrow keeps those searches and their results out of its answers, so your agent finds the original and not the last time it asked.
- **It drops most tool output.** Most of a transcript is tool output and repeated context. Of a long tool result, Marrow keeps about 150 bytes from each end and up to three lines with words such as "failed" or "passed".
- **It packs what's left.** The text it kept from my history is 5.5 GB, which compresses to 1.4 GB. The lists of which message holds which word take 0.5 GB for 8.6 million messages and tool calls. They store only the distance from one message to the next, and a count of up to three fits in the same number.

What [Blood](https://github.com/anomalyco/blood) adds:

- **It starts right away.** Blood compiles to a native program without a garbage collector. Marrow starts in about 4 ms, so it doesn't need a server in the background.
- **It reads the index in place.** Marrow maps the index tables from disk and uses them without copying. The compiler refuses code that still uses a table after its file is closed. A search of the 2.2 GB index takes about 170 MB of memory.
- **Doing two things at once is one line.** `all { Catalog.load(home)?, look(...) }` loads the list of transcripts while it looks for new ones, and waits for both. Splitting the scoring over the cores is one call too.
- **The standard library has the rest.** Compression, hashing and a JSON reader that walks a line without allocating memory are built in. Marrow has no other dependencies and is one 3.0 MB file.

## Good to know

- **It searches by keyword.** Not every word has to match, so your agent can try several terms at once.
- **It keeps everything you and your agent wrote,** but only the start, end and a few key lines of tool output. Text from the middle of a long log can't be found.
- **It searches all your projects at once,** so an agent in one project can find text from another. The guide says [how to leave one out](docs/guide.md#leave-a-project-out).
- **Your index can outlive your transcripts.** Claude Code deletes them after 30 days unless you change that. `marrow forget ID --yes` takes a session out and keeps it out.
- **It redacts what looks like a key or password,** but can't catch everything. Treat the index in `~/.marrow` the same way you treat your transcripts.

The [guide](docs/guide.md) has the rest: settings, privacy, how it works, and answers to common questions.

## Build it yourself

Marrow is written in [Blood](https://github.com/anomalyco/blood) 0.0.22 and uses only its standard library. [CONTRIBUTING.md](CONTRIBUTING.md) says how to build and test it.

[MIT license](LICENSE)
