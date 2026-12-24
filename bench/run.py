#!/usr/bin/env python3
"""Run every tool on the same transcripts and questions.

usage: python3 run.py DATA_DIR TOOLS_DIR OUT_DIR [--tools a,b] [--no-index] [--styles short,words,sentence]
                     [--questions FILE]   (recall-eval: DATA_DIR/questions.jsonl from get_recall_eval.py)

DATA_DIR comes from get_data.py; TOOLS_DIR holds the programs (paths in tools.py), and a tool that is
not there is left out. Writes one JSON file per tool to OUT_DIR and prints a table. On a Mac all runs
are cut off from the network.
"""
import argparse, glob, json, os, re, shutil, statistics as st, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import tools, env

A = argparse.ArgumentParser(); A.add_argument('data'); A.add_argument('bin'); A.add_argument('out')
A.add_argument('--tools', default=''); A.add_argument('--no-index', action='store_true'); A.add_argument('--styles', default='short,words,sentence'); A.add_argument('--limit', type=int, default=0); A.add_argument('--questions', default='')
A = A.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); data, bin, out = map(os.path.abspath, (A.data, A.bin, A.out))
home, idx = data + '/home', data + '/index'; os.makedirs(idx, exist_ok=True); os.makedirs(out, exist_ok=True)
NONET = ['sandbox-exec', '-p', '(version 1)(allow default)(deny network*)(allow network* (local unix))'] if sys.platform == 'darwin' else []
T, E0 = tools(bin, home, idx), env(home, idx, bin); E = E0
STYLES = A.styles.split(',')


def run(cmd, timeout=120):
    """(output, milliseconds, peak MB, exit code, errors, processor seconds) of one command."""
    with tempfile.TemporaryFile() as o, tempfile.TemporaryFile() as e:
        t = time.perf_counter()
        p = subprocess.Popen(NONET + cmd, stdout=o, stderr=e, stdin=subprocess.DEVNULL, env=E, cwd='/')
        end = time.time() + timeout
        while True:
            pid, status, use = os.wait4(p.pid, os.WNOHANG)
            if pid: break
            if time.time() > end: p.kill(); _, status, use = os.wait4(p.pid, 0); break
            time.sleep(.0005 if time.perf_counter() - t < 2 else .05)
        ms = (time.perf_counter() - t) * 1000; p.returncode = os.waitstatus_to_exitcode(status)
        o.seek(0); e.seek(0)
        return o.read().decode('utf-8', 'replace'), ms, use.ru_maxrss / (1e6 if sys.platform == 'darwin' else 1e3), p.returncode, e.read().decode('utf-8', 'replace'), use.ru_utime + use.ru_stime


def norm(t): return ' '.join(re.findall(r'\w+', re.sub(r'\\[ntr"]', ' ', t).lower()))
def size(p):
    """Bytes on disk, a file with several names counted once."""
    s = {}
    for d, _, fs in os.walk(p):
        for f in fs: x = os.lstat(d + '/' + f); s[x.st_ino] = x.st_blocks * 512
    return sum(s.values())
def uniq(x): return list(dict.fromkeys(i for i in x if i))
def line(c): return ' '.join(c).replace(bin, 'TOOLS_DIR').replace(data, 'DATA_DIR').replace(HERE, 'bench').replace(sys.executable, 'python3')


Q = [json.loads(l) for l in open(A.questions or HERE + '/questions.jsonl')]
if 'short' not in Q[0]: STYLES = ['sentence']
if A.limit: Q = Q[:A.limit]
if 'answers' in Q[0]:  # our own questions: which other sessions hold the answer too
    texts = {}
    for p in glob.glob(home + '/.claude/projects/**/*.jsonl', recursive=True) + glob.glob(home + '/.codex/sessions/**/*.jsonl', recursive=True):
        texts[re.findall(r'[0-9a-f]{8}-[0-9a-f-]{27}', p)[-1]] = p
    hay = {s: norm(open(p, encoding='utf-8', errors='replace').read()) for s, p in texts.items()}
    for q in Q: q['sessions'] = [q['session']]; q['stretches'] = [norm(a) for a in q['answers']]; q['also'] = {s for s, h in hay.items() if any(a in h for a in q['stretches'])} | {q['session']}
    del hay

for name in A.tools.split(',') if A.tools else T:
    t = T[name]; gone = [c for c in t['version'] if c.startswith(bin) and not os.path.exists(c)] or [c for c in t['version'][:1] if not shutil.which(c)]
    if not A.no_index: gone += [f'{bin}/models/{m}' for m in t.get('models', {}) if not os.path.isdir(f'{bin}/models/{m}')]
    if gone: print(f'{name}: left out, there is no {gone[0]}', flush=True); continue
    E = dict(E0, **t.get('env', {})); f = f'{out}/{name}.json'; r = json.load(open(f)) if os.path.exists(f) else {}
    if not A.no_index and t['index']:
        for s in t['store']: shutil.rmtree(s, ignore_errors=True); os.makedirs(s)
        for m, to in t.get('models', {}).items(): shutil.copytree(f'{bin}/models/{m}', to, symlinks=True)
        if name == 'marrow': open(idx + '/marrow/roots', 'w').write(f'bench\tclaude\t{home}/.claude/projects\nbench\tcodex\t{home}/.codex/sessions\n')
        slow = ['taskpolicy', '-b'] if sys.platform == 'darwin' and (t.get('models') or t.get('heavy')) else []  # embedding stays on the background cores
        x = [run(slow + c, 7200) for c in t['index']]
        r['index'] = dict(seconds=round(sum(i[1] for i in x) / 1000, 1), cpu=round(sum(i[5] for i in x), 1), peak_mb=round(max(i[2] for i in x)), codes=[i[3] for i in x], commands=[line(c) for c in t['index']])
        r['index']['mb'] = round((sum(size(s) for s in t['store']) - sum(size(m) for m in t.get('models', {}).values())) / 1e6, 1)
    if any(r.get('index', {}).get('codes', [])): print(f"{name}: indexing failed, not asked: {r['index']['codes']} {(x[-1][0] + x[-1][4])[-300:] if not A.no_index else ''}", flush=True); continue
    r['version'] = run(t['version'])[0].strip().split('\n')[0]; r['ask'] = line(t['ask']('WORDS')); r['styles'] = {}
    for style in STYLES:
        rows = []
        for q in Q:
            ranked = run(t['rank'](q[style]))[0]; ids = uniq(t['ids'](ranked))
            o, ms, mb, code, err, _ = run(t['ask'](q[style])); n = norm(o)
            c = t['open'](o, ranked) if 'open' in t else None; more = run(c)[0] if c else ''
            both = n + ' | ' + norm(more)
            first = lambda good: next((i + 1 for i, s in enumerate(ids) if s in good), 99)
            rows.append(dict(id=q['id'], kind=q['kind'], rank=first(q['sessions']), rank_any=first(q.get('also', q['sessions'])), seen=any(a in n for a in q['stretches']), opened=any(a in both for a in q['stretches']), chars=len(o), chars_opened=len(o) + len(more), ms=round(ms, 1), mb=round(mb), code=code, err=err[-200:] if code else ''))
        r['styles'][style] = rows
        k = len(rows); share = lambda c: f'{100 * sum(map(c, rows)) / k:3.0f}%'
        print(f"{name:22} {style:9} first {share(lambda x: x['rank'] == 1)}  top5 {share(lambda x: x['rank'] <= 5)}  answer shown {share(lambda x: x['seen'])}  after opening {share(lambda x: x['opened'])}  tokens {st.median(x['chars'] for x in rows) / 4:5.0f} / {st.median(x['chars_opened'] for x in rows) / 4:5.0f}  ms {st.median(x['ms'] for x in rows):6.0f}  MB {max(x['mb'] for x in rows):5}  failed {sum(x['code'] != 0 for x in rows)}  index {r.get('index', {}).get('seconds')} s {r.get('index', {}).get('mb')} MB", flush=True)
    json.dump(r, open(f, 'w'), indent=1)
