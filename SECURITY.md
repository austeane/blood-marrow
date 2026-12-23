# Security

## Reporting a problem

Please don't open a public issue. Use "Report a vulnerability" on the Security tab of this repository. You should get an answer within a week. Fixes go into the newest release only.

Please never send a real transcript or a real key. A made-up transcript that shows the problem is enough.

## What Marrow does with your data

Marrow reads the transcripts of your coding agents. They hold what you typed, what the agents wrote, the commands they ran and parts of your files, so they can also hold passwords and private text.

- It makes no network connections, and it runs no other programs.
- What a search prints goes to the agent that ran it, and so to the company whose model that agent uses, like everything else the agent reads.
- It never changes or deletes a transcript.
- Its index is in `~/.marrow`. On a Mac and on Linux, Marrow lets only your user account into that folder. On Windows it sets no rights of its own: the folder gets those of your user folder, which other accounts can't open, except administrators and the system. If you put the index somewhere else with `MARROW_HOME`, check who can read it there. The index is not encrypted. It keeps the text of transcripts that you or an agent delete later. `marrow forget ID --yes` removes one session from it; copies you made of that folder yourself, such as a backup or Time Machine, still hold the text. To remove everything Marrow has stored, delete that folder.
- Before it stores a text, it replaces what looks like a key, a password or a private key with `[secret]`. It does this by shape, so it can't find them all: a password in an ordinary sentence gets through. Treat the index as you treat the transcripts.
- `marrow raw` prints the original line of a transcript, with nothing masked.

Transcripts can hold text from web pages and files that other people wrote. An agent that searches with Marrow reads that text again. The skill tells it to treat results as a record and not as instructions, but a model may not always follow that.

## What counts as a problem

These do: a transcript that makes Marrow crash, run something, write anywhere but in its own folder (or, for `marrow setup`, in the agents' folders for skills) or send control codes to your terminal; an index that other users can read; a common kind of key that is not masked.
