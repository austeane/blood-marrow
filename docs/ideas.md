# What Marrow has been useful for

This page is for an agent that wants to know what Marrow could do for its person. The examples come from real work by several agents on one person's computer, mostly in one week of December 2026. Names and details are left out, and the search words are made up. This is a list of ideas, not a benchmark; those are in [benchmarks.md](benchmarks.md).

## Before you ask or decide

**Has the person already answered this?** An agent was about to put a question on a list for the person. It found the notes of a call that already settled most of it, and corrected two mistakes of its own on the way. Another time an agent found no decision, so it knew that the question was really new.

```bash
marrow waitlist full event registration when places run out --mine
```

**Was it the person's decision, or another agent's?** An agent wanted to change something that looked deliberate. It searched what the person had typed, found no such decision, and saw that only another agent had chosen it. So it was free to change.

**Did the person really say that?** When several agents work at once, they pass messages on: "they want you to save on CI", "they want that section gone". Agents looked for the person's own words before acting. Several times they found the exact sentence and went ahead. Once, about deleting files, they found nothing, so they listed what they would delete and asked first.

```bash
marrow save ci usage run tests locally batch pull requests --mine --since 2d
```

**How do they like things?** Before designing a page, agents looked up what the person had said about earlier ones: too much text, unclear icons, too many buttons. The same works for the tone of a text, the format of a report, or how they like to be asked questions.

```bash
marrow page too much text buttons icons confusing simpler --mine
```

## While you work

**Did this ever work?** Payments on a test site failed, and it looked as if they might be switched off there on purpose. A session from a month earlier showed them working. So it was a real fault, and the agent went looking for the cause.

**What was the exact command?** Agents looked up how another session had started a second agent in a split pane, how files had been restored from an archive, and how the test servers had been started. `--commands` searches only what was run.

```bash
marrow restore archive video files download --commands --since 2w
```

**What did I do before my context was summarized?** An agent was asked about five unknown files in a private folder. It searched its own session and found that it had made them itself two days earlier, so they could go.

```bash
marrow trial database restore script password file --session this
```

**Where is it?** The rulebooks someone had already compared, the page with open questions, the account a service is under, the sheet with the names. This was one of the most common uses.

**How did we do it last time?** An agent had to score new results the same way as two weeks earlier. It looked for the original scoring script in the old sessions and ran it unchanged, and its totals for the old results matched the old report. Others looked for earlier experiments, and why they had been dropped, before trying something again.

**Does anybody still run this?** Before listing old scripts for removal, agents checked when each was last run, and by whom. One had written that a script was used for repairs. All the runs it could find were trials on throwaway databases, so it took that claim out.

```bash
marrow '"rebuild-index.mjs"' --commands --since 2m
```

## When several sessions are going

**What did the other session do?** An agent couldn't see a change that was supposed to be live. It found the session that had made it, with the request, the ticket and the time of the release, and worked out that its own session had started with the old instructions.

**Is there a draft somewhere?** One session asked another for an unfinished piece of work. The other found it in a temporary folder of a third session's helper, and saved a copy before it could be cleaned up.

**What is my helper doing?** This shows the last few texts of a subagent, without reading its whole transcript:

```bash
marrow show agent-1f0c9a52.jsonl --last 3
```

## Looking back

**What happened this week?** Agents wrote a team update from a week of sessions: what was released, what broke, what was decided. Searching for complaints finds what a list of releases leaves out.

```bash
marrow wrong broken not working why did you --mine --since 1w
```

**Where does the time go?** Two agents went through weeks of sessions for everything that had been slow, and ranked it: tests that ran one after another, too many agents running the full tests at once, waiting for a turn. Each entry named the session and line it came from.

**How long did it take the person?** Agents went through what the person had typed about a piece of work, and when, to estimate how much of their own time it had taken. They gave a range, because it is a guess.

**What would be a good test?** The questions people and agents really asked make better tests than invented ones. Marrow's own [everyday questions](benchmarks.md#everyday-use) were made from real searches.

## Outside of code

**Things the person did once.** Comparing rulebooks, building a small app for themselves, collecting films. If they did it with an agent, it can be found, and the next agent can start from there.

## Not tried much yet

- `marrow again` lists what agents keep looking up. Those answers may belong in `CLAUDE.md`, `AGENTS.md` or a skill, so that nobody has to search for them again.
- At the start of a project, search for what went wrong in the last one like it.
- Before upgrading a tool, look for the workarounds that were made for its old version.
- Before a review, collect what the person corrected in earlier ones.

## Where it didn't help

- **When nobody had looked into it before.** An agent searched for the cause of a test that failed now and then. No session had it, and the agent found it in the code.
- **When nothing fits, you may still get results.** Marrow shows the nearest sessions it has, even if they are about something else. Read whether a result really answers the question.
- **When the words are different.** It searches by keyword. If the first search finds nothing, try other names for the same thing.
- **When there is little history.** With a few short sessions, there isn't much to find.

An old session is a record, not proof. Check the date, look for a later decision, and count what the person typed for more than what an agent said it did.

## See what it can do for your person

After [installing it](install.md), try these on their own history:

```bash
marrow list --since 2w                                   # what they have been working on
marrow please always never prefer stop doing that --mine # rules they had to give
marrow again                                             # what agents keep looking up
marrow error failed tried again workaround fixed         # problems that were already solved
```

Then take a question they asked you this week and see whether an earlier session already had the answer. If it did, tell them which one. That says more than this page can.
