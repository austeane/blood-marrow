"""What an agent can do with ripgrep alone. usage: baseline.py HOME LIMIT WORDS

One count per word, then the files holding the most different words, newest first among equals,
each with its first three matching stretches of text."""
import subprocess, sys, os, re, collections
home, limit, words = sys.argv[1], int(sys.argv[2]), [w for w in dict.fromkeys(sys.argv[3].lower().split()) if len(w) > 2]
dirs = [home + '/.claude/projects', home + '/.codex/sessions']; hit = collections.Counter()
for w in words:
    for p in subprocess.run(['rg', '-l', '-i', '-F', '-j', '3', '--hidden', '--no-ignore', '-e', w] + dirs, capture_output=True, text=True).stdout.split('\n'):
        if p: hit[p] += 1
for p in sorted(hit, key=lambda p: (-hit[p], -os.path.getmtime(p)))[:limit]:
    print('==', p, f'{hit[p]} of {len(words)} words')
    alt = '|'.join(re.escape(w) for w in sorted(words, key=len, reverse=True))
    print(subprocess.run(['rg', '-i', '-n', '-o', '-m', '3', '--max-columns', '400', '.{0,120}(' + alt + ').{0,160}', p], capture_output=True, text=True).stdout[:900])
