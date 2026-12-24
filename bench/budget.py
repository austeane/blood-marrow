#!/usr/bin/env python3
"""The same amount of text for each tool: is the answer on screen when Marrow prints as much as funes, and funes as little as Marrow?

usage: python3 budget.py DATA_DIR TOOLS_DIR QUESTIONS OUT.json marrow|funes     (index first, with run.py)
"""
import json, os, re, statistics as st, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import env, tail_id, tools
data, bin, qf, out, name = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), *sys.argv[3:6]; home, idx = data + '/home', data + '/index'
norm = lambda t: ' '.join(re.findall(r'\w+', re.sub(r'\\[ntr"]', ' ', t).lower()))
NONET = ['sandbox-exec', '-p', '(version 1)(allow default)(deny network*)(allow network* (local unix))'] if sys.platform == 'darwin' else []
E = dict(env(home, idx, bin), **tools(bin, home, idx)[name].get('env', {}))
WAYS = {'marrow': {f'--limit {n}': (lambda q, n=n: [bin + '/marrow', '--limit', str(n), q]) for n in (6, 12, 24, 36, 100)} | {f'open first {n}': n for n in (1, 2, 4, 6)},
        'funes': {**{f'--k {n}': (lambda q, n=n: [bin + '/funes/funes', 'recall', '--k', str(n), '--', q]) for n in (1, 2, 3)}, '--oneline': lambda q: [bin + '/funes/funes', 'recall', '--oneline', '--', q]}}[name]
def text(cmd): return subprocess.run(NONET + cmd, env=E, capture_output=True, text=True, stdin=subprocess.DEVNULL)
def opened(q, n):
    """What an agent reads that searches and then opens the best line of the first n sessions."""
    p = text([bin + '/marrow', q]); hits = [x for x in json.loads(text([bin + '/marrow', '--json', q]).stdout or '[]') if x.get('passages')][:n]
    for x in hits: p.stdout += text([bin + '/marrow', 'show', tail_id(x['passages'][0]['path'])[:8], str(x['passages'][0]['line'])]).stdout
    return p
Q = [json.loads(l) for l in open(qf)]; res = {}
for way, cmd in WAYS.items():
    rows = []
    for q in Q:
        p = opened(q['words'], cmd) if isinstance(cmd, int) else text(cmd(q['words'])); o = norm(p.stdout)
        rows.append(dict(id=q['id'], shown=any(norm(a) in o for a in (q['stretches'] if 'stretches' in q else q['answers'])), tokens=len(p.stdout) // 4, code=p.returncode))
    res[way] = rows; json.dump(res, open(out, 'w'), indent=1)
    print(f"{name} {way:12} answer on screen {100 * sum(r['shown'] for r in rows) / len(rows):.0f}%  tokens median {st.median(r['tokens'] for r in rows):.0f} mean {st.mean(r['tokens'] for r in rows):.0f}  failed {sum(r['code'] != 0 for r in rows)}", flush=True)
