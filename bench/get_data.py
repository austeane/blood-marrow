#!/usr/bin/env python3
"""Download the benchmark's transcripts and lay them out as Claude Code and Codex would.

usage: python3 get_data.py DATA_DIR

The transcripts are 872 real coding sessions from SWE-chat (Baumann et al. 2026, ODC-BY),
all from repositories under MIT or Apache-2.0. sessions.tsv lists them. This script fetches
each one from Hugging Face at a fixed revision and checks its size and git hash. Nothing from
the data set is stored in this repository.
"""
import sys, os, json, hashlib, re, urllib.request, datetime
from concurrent.futures import ThreadPoolExecutor

REV = 'f6cbfbbc935ba714a53e093eda99166a39048f2e'
URL = 'https://huggingface.co/datasets/cfahlgren1/SWE-chat/resolve/%s/traces/%s.jsonl'
HERE = os.path.dirname(os.path.abspath(__file__))


def fetch(row, cache):
    sid, repo, agent, size, blob = row
    p = f'{cache}/{sid}.jsonl'
    if not os.path.exists(p):
        for attempt in range(4):
            try:
                b = urllib.request.urlopen(URL % (REV, sid), timeout=60).read()
                break
            except Exception as e:
                if attempt == 3: raise
        if len(b) != int(size): sys.exit(f'{sid}: expected {size} bytes, got {len(b)}')
        if len(blob) == 40 and hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest() != blob:
            sys.exit(f'{sid}: wrong hash')
        open(p, 'wb').write(b)
    return p


def place(row, p, home):
    """Put a transcript where its agent would have written it, dated by its own last record."""
    sid, repo, agent, *_ = row
    cwd, first, last, codex = None, None, None, False
    raw = open(p, encoding='utf-8', errors='replace').read()
    for line in raw.split('\n'):
        if not line.strip(): continue
        try: d = json.loads(line)
        except ValueError: continue
        if d.get('type') in ('session_meta', 'response_item', 'turn_context'): codex = True
        cwd = cwd or d.get('cwd') or (d.get('payload') or {}).get('cwd') if isinstance(d.get('payload', {}), dict) else cwd
        t = d.get('timestamp')
        if isinstance(t, str) and re.match(r'20\d\d-', t): first = first or t; last = t
    first = first or '2026-01-01T00:00:00Z'
    if codex:
        day = first[:10].replace('-', '/')
        q = f'{home}/.codex/sessions/{day}/rollout-{first[:19].replace(":", "-")}-{sid}.jsonl'
    else:
        slug = re.sub(r'[^A-Za-z0-9]', '-', cwd or '/work/' + repo.split('/')[1])
        q = f'{home}/.claude/projects/{slug}/{sid}.jsonl'
    os.makedirs(os.path.dirname(q), exist_ok=True)
    if not os.path.exists(q): os.link(p, q)
    if last:
        s = datetime.datetime.fromisoformat(last.replace('Z', '+00:00')).timestamp()
        os.utime(q, (s, s))
    return codex


def main():
    data = os.path.abspath(sys.argv[1])
    cache, home = data + '/raw', data + '/home'
    os.makedirs(cache, exist_ok=True)
    rows = [l.rstrip('\n').split('\t') for l in open(HERE + '/sessions.tsv')][1:]
    with ThreadPoolExecutor(6) as ex: paths = list(ex.map(lambda r: fetch(r, cache), rows))
    n = sum(place(r, p, home) for r, p in zip(rows, paths))
    print(f'{len(rows)} sessions ({n} Codex), {sum(int(r[3]) for r in rows) / 1e6:.0f} MB, in {home}')


main()
