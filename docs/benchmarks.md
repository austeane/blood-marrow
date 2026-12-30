# Benchmarks

## Accuracy vs. cost

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="chart-cost-dark.svg">
  <img alt="Accuracy on 80 questions vs. cost per answer, one line per tool" src="chart-cost-light.svg" width="720">
</picture>

Each line connects Haiku 5.5, Sonnet 5.6 and Opus 5.6 for one tool. Up is more questions answered right, out of 80. Left is a cheaper answer at list prices, on a log scale.

The pale band is the frontier, where nothing else is both cheaper and more accurate. Three of its four points are Marrow; the fourth is funes with Haiku 5.5. With Opus 5.6, Marrow, funes and ctx each got 76 right. Marrow averaged 14 cents an answer, and the others 29 to 59 cents.

## Search speed vs. index size

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="chart-speed-dark.svg">
  <img alt="Searches per minute vs. index size, one point per tool" src="chart-speed-light.svg" width="720">
</picture>

Each point is one tool searching 50,909 transcripts (10 GB), more than half of them written by subagents. Up is more searches per minute, run one after another. Left is a smaller index. Both scales are logarithmic.

Marrow takes 0.12 s a search with a 2.2 GB index. The band also passes through the two options that use less disk: deja-vu (1.8 s, 1.4 GB) and grep alone (11 s, no index). deja-vu skips subagent transcripts unless you turn them on. With them, its index is 2.2 GB, the same as Marrow's.

## Accuracy vs. tokens read

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="chart-tokens-dark.svg">
  <img alt="Accuracy on 80 questions vs. tokens read per answer, one line per tool" src="chart-tokens-light.svg" width="720">
</picture>

The same three models and 80 questions, one line per tool. Left is fewer tokens read from the tool on the median question, on a log scale.

Every point on the frontier is Marrow. With Opus 5.6, the agent read 5,300 tokens with Marrow and 11,900 to 24,100 with the others.

## Other models

Weaker models do worse with every tool. On the four older or smaller ones (Haiku 4.5, Opus 4.5, Sonnet 4.6 and Haiku 5.5), funes did best, with 196 of 320 right vs. 185 for Marrow; on Sonnet 5.6 and Opus 5.6, the tools are close. In a separate test without an agent, on 240 questions by Hugging Face, who make funes, one funes search shows the answer 75% of the time vs. 50% for Marrow. With Marrow, the agent more often searches again or opens the session.

## Everyday use

Opus also answered 60 questions taken from real searches that agents had made in the 50,909 transcripts. Marrow 0.1.0 got 51 right, ctx and grep alone 53, funes and memex 52, cass 50, deja-vu 48, claude-history 46 and episodic-memory 45. Answers took 10,000 tokens with Marrow and 15,000 to 32,000 with the others.

For what agents have used it for, see [ideas.md](ideas.md).

## How we measured

### Answers, tokens and cost

Claude Opus 5.6 answered 80 questions about 872 public sessions, one tool at a time. Marrow 0.5.0 answered them three times and got 75, 76 and 77 right; tables and charts show the middle run. The other tools answered once. The gaps in right answers are small enough to be chance. Tokens are what the agent read from the tool on the median question. At list prices, answers averaged 14 cents with Marrow and 29 to 59 cents with the others.

### Time and size

Time and size are from one person's 50,909 transcripts (10 GB) on an Apple M4 Max. Many of the originals are gone, so the transcripts were restored from Marrow's index with long tool outputs truncated; every tool read the same files. ctx and deja-vu were timed later the same day, when the Mac was somewhat busier. Marrow was timed in version 0.1.0; 0.5.0 [is as fast](comparison.md#on-a-large-history).

### Who ran it, and how to repeat it

Marrow's author had the questions written and ran every tool. See [all results](comparison.md) and [how to repeat them](../bench/README.md) (everything except the tests on the private transcripts).
