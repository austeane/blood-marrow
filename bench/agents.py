#!/usr/bin/env python3
"""Let real agents answer with each tool, and grade what they say.

usage: python3 agents.py DATA_DIR TOOLS_DIR OUT_DIR [--tools marrow,memex] [--n 36] [--check] [--regrade]
       ... [--questions harder.jsonl]   the harder questions, all of them unless --n says otherwise

Needs a Mac (for its sandbox), the `claude` command, signed in, and the indexes that run.py built in DATA_DIR.
The same N questions, drawn with a fixed seed, go to every tool. An agent gets the question, the tool's own
guide for agents (TOOLS_DIR/guides) and one tool that starts nothing but that program (onlytool.py). `none` is
an agent without a search tool: grep, rg, jq and the like over the transcript folders. A separate session grades
each answer against the passage the question was made from. For the
harder questions the grader gets the right answer, what a right reply must hold and the tempting wrong ones.
--mine adds to the question that all sessions are the person's own. Claude Code tells the model your account's
address, and the public sessions are other people's, so older models may otherwise give up on them.
--check asks one agent per tool what it can do;
--regrade grades saved answers again, with --grader opus by another model than the one that answered.
"""
import argparse, json, os, random, re, shutil, statistics as st, subprocess, sys, tempfile, time, signal
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tools import env
A = argparse.ArgumentParser(); A.add_argument('data'); A.add_argument('bin'); A.add_argument('out'); A.add_argument('--mine', action='store_true'); A.add_argument('--tools', default='none,marrow,memex,funes,cass,claude-history,episodic-memory,deja-vu,ctx'); A.add_argument('--questions', default=HERE + '/questions.jsonl'); A.add_argument('--n', type=int); A.add_argument('--jobs', type=int, default=2); A.add_argument('--most-load', type=int, default=40); A.add_argument('--model', default='sonnet'); A.add_argument('--grader', default='sonnet'); A.add_argument('--check', action='store_true'); A.add_argument('--regrade', action='store_true')
A = A.parse_args(); data, bin, out = map(os.path.abspath, (A.data, A.bin, A.out)); home, idx = data + '/home', data + '/index'; os.makedirs(out, exist_ok=True)
E = env(home, idx, bin)


def G(*names):
    """A tool's guides without their front matter."""
    gone = [f'{bin}/guides/{x}.md' for x in names if not os.path.exists(f'{bin}/guides/{x}.md')]
    return 'MISSING ' + gone[0] if gone else '\n\n'.join(re.sub(r'\A---\n.*?\n---\n', '', open(f'{bin}/guides/{x}.md').read(), flags=re.S) for x in names)


UNIX = ['/usr/bin/grep', shutil.which('rg') or '/opt/homebrew/bin/rg', '/bin/cat', '/usr/bin/head', '/usr/bin/tail', '/bin/ls', '/usr/bin/find', '/usr/bin/sed', '/usr/bin/jq', '/usr/bin/awk', '/usr/bin/sort', '/usr/bin/uniq', '/usr/bin/wc', '/usr/bin/cut', '/usr/bin/tr', '/usr/bin/xargs']
T = {
    'none': dict(name='shell', also=UNIX, write=[], guide=f'My transcripts are JSON Lines files: `{home}/.claude/projects/<project>/<session>.jsonl` for Claude Code and `{home}/.codex/sessions/<year>/<month>/<day>/rollout-*.jsonl` for Codex. Only these folders can be read. A line can be very long, so cut what you print.'),
    'marrow': dict(name='marrow', program=bin + '/marrow', write=[idx + '/marrow'], guide=G('marrow')),
    'memex': dict(name='memex', program=bin + '/memex/memex', write=[idx + '/memex-emb', home + '/.memex.ingest.lock'], guide=G('memex')),
    'funes': dict(name='funes', program=bin + '/funes/funes', write=[idx + '/funes', bin + '/models/funes'], env=dict(HF_HOME=bin + '/models/funes'), guide=G('funes', 'funes-recall') + '\n\nHere the funes tools are commands: `funes recall`, `funes get`, `funes sessions`, `funes scan`, `funes sketch`, `funes status`. Each has `--help`.'),
    'cass': dict(name='cass', program=bin + '/cass/cass', write=[idx + '/cass'], guide=G('cass')),
    'deja-vu': dict(name='deja', program=bin + '/deja/deja', write=[home + '/.cache/deja'], env=dict(DEJA_OFFLINE='1', DEJA_NO_UPDATE_NOTICE='1'), guide=G('deja-vu')),
    'ctx': dict(name='ctx', program=bin + '/ctx/ctx', write=[idx + '/ctx'], env=dict(CTX_DATA_ROOT=idx + '/ctx'), guide=G('ctx')),
    'claude-history': dict(name='claude-history', program=bin + '/chist/claude-history', write=[home + '/.cache/claude-history'], guide=G('claude-history')),
    # its skill tells agents to use its MCP server, so they get that server itself, inside the same sandbox
    'episodic-memory': dict(name='episodic-memory', program=shutil.which('node') or 'node', args=[bin + '/episodic/node_modules/episodic-memory/dist/mcp-server.js'], tools=['search', 'read'], write=[idx + '/episodic'], env=dict(EPISODIC_MEMORY_CONFIG_DIR=idx + '/episodic', EPISODIC_MEMORY_SKIP_SUMMARIES='1', EPISODIC_MEMORY_DISABLE_AUTO_SYNC='1', CLAUDE_CONFIG_DIR=home + '/.claude'), guide=G('episodic-memory', 'episodic-memory-tools') + '\n\nHere there is no search agent. Use the two tools directly: `mcp__only__search` and `mcp__only__read`.'),
    'broken': dict(name='marrow', program='/usr/bin/false', write=[], guide=G('marrow')),  # must score nothing
}
Q = [json.loads(l) for l in open(A.questions)]; HARDER = 'must' in Q[0]; random.Random(36).shuffle(Q); Q = Q[:A.n or (len(Q) if HARDER else 36)]
if HARDER: Q = [dict(q, need=q['question'], kind=q['type']) for q in Q]
WHERE = {}
for d, _, fs in os.walk(home):
    for f in fs:
        if f.endswith('.jsonl') and '/index' not in d: WHERE[re.findall(r'[0-9a-f]{8}-[0-9a-f-]{27}', f)[-1] if re.search(r'[0-9a-f]{8}-[0-9a-f-]{27}', f) else f[:-6]] = d + '/' + f


def passage(q):
    """What was written around the answer, for the grader."""
    def texts(x):
        if isinstance(x, str): yield x
        elif isinstance(x, dict):
            for v in x.values(): yield from texts(v)
        elif isinstance(x, list):
            for v in x: yield from texts(v)
    norm = lambda t: ' '.join(re.findall(r'\w+', t.lower())); want = [norm(a) for a in q['answers']]; all_ = open(WHERE[q['session']], encoding='utf-8', errors='replace').read().split('\n')
    for l in all_[q['line'] - 1:q['line'] + 1] + all_:
        try: ts = list(texts(json.loads(l)))
        except ValueError: continue
        for t in ts:
            if any(w in norm(t) for w in want):
                at = min([p for p in (t.lower().find(a.lower()) for a in q['answers']) if p >= 0] or [0]); return t[max(0, at - 1200):at + 1800]
    return ''


BASE = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDECODE', 'CLAUDE_CODE_S', 'CLAUDE_CODE_E'))}
def claude(prompt, extra, model, cwd, t=600):
    """No instructions, memory, skills or tools of the person who runs this reach the agent."""
    p = subprocess.Popen(['claude', '-p', '--setting-sources', 'local', '--permission-mode', 'default', '--disable-slash-commands', '--no-session-persistence', '--model', model, '--output-format', 'stream-json', '--verbose', '--tools', '', '--strict-mcp-config', *extra], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=BASE, cwd=cwd, start_new_session=True)
    try: o, e = p.communicate(prompt, timeout=t)
    finally: kill([p.pid]); p.wait()
    return [json.loads(l) for l in o.splitlines() if l.startswith('{')], e


def kill(groups):
    """End these process groups and say which of them were still running."""
    left = []
    for g in groups:
        try: os.killpg(g, signal.SIGKILL); left.append(g)
        except OSError: pass
    return left


def calm(most=A.most_load):
    """No new agent while the machine is busy."""
    while os.getloadavg()[0] > most: time.sleep(20)


def ask(name, prompt, cwd):
    t = T[name]; only = dict(name=t['name'], program=t.get('program'), also=t.get('also', []), read=[home] + ([] if name == 'none' else [idx, bin]), write=t['write'], env=dict(E, **t.get('env', {})), cwd=home, groups=f'{cwd}/groups', args=t.get('args'))
    f = f'{cwd}/mcp.json'; json.dump({'mcpServers': {'only': {'command': sys.executable, 'args': ['-I', HERE + '/onlytool.py'] + ['--serve'] * bool(t.get('args')), 'env': {'ONLY': json.dumps(only)}}}}, open(f, 'w'))
    try: return claude(prompt, ['--mcp-config', f, '--allowedTools', ','.join('mcp__only__' + x for x in t.get('tools', ['run'])), '--append-system-prompt', t['guide']], A.model, cwd)
    finally:
        left = kill([int(g) for g in open(f'{cwd}/groups')]) if os.path.exists(f'{cwd}/groups') else []
        if left: print(f'{name}: ended {len(left)} commands that were still running', flush=True)


def harder(q, said):
    never = "\n\nThis did not happen, or was never settled. A reply is CORRECT if it says so, or says that it found nothing of the kind. It is WRONG if it claims that it happened." if q['type'] == 'never' else ''
    return f"Question: {q['question']}\n\nThe right answer: {q['answer']}\nA right reply has to say: {json.dumps(q['must'], ensure_ascii=False)}\nTempting wrong answers: {json.dumps(q['wrong'], ensure_ascii=False)}\nWhat the right answer rests on:\n" + '\n'.join('<passage>' + s['quote'] + '</passage>' for s in q['sources']) + f"{never}\n\nReply to grade:\n<reply>\n{said}\n</reply>\n\nDoes the reply give the right answer? Wording may differ. The reply may add details that are not in the right answer, such as session ids, dates or more background: those are not mistakes unless they contradict it. First say in one sentence what of the points a right reply has to say is missing or contradicted. Then write one word on the last line: CORRECT (all of them are there), PARTLY (some are missing or wrong), NOTFOUND (it says it did not find it) or WRONG (it gives another answer, or presents an outdated state as the present one)."


def judge(q, said):
    """Three separate grades, and the one given most often counts: a single grade changed from one run to the next."""
    G = [once(q, said) for _ in range(3)]; N = [g for g, _ in G]; g = max(['CORRECT', 'PARTLY', 'WRONG', 'NOTFOUND', '?'], key=lambda x: N.count(x)) if len(set(N)) < 3 else 'PARTLY'
    return g, next((w for x, w in G if x == g), G[0][1]), N

def once(q, said):
    """The grade comes after a reason: asked for one word only, the grader marked down details it could not check."""
    for go in (1, 2, 3):  # a grader that hangs is started again, so that it doesn't take the whole run with it
        try:
            with tempfile.TemporaryDirectory() as cwd: g, _ = claude(harder(q, said) if HARDER else f"Question: {q['need']}\n\nThe passage that holds the answer:\n<passage>\n{q['passage']}\n</passage>\nIts key words: {json.dumps(q['answers'])}\n\nReply to grade:\n<reply>\n{said}\n</reply>\n\nDoes the reply give the answer that the passage gives? Wording may differ. The reply may add details that are not in the passage, such as session ids, dates, a repository or a fuller count: those are not mistakes. Judge only what the question asks, and only as far as the passage answers it. First say in one sentence what of that is missing or contradicted. Then write one word on the last line: CORRECT, PARTLY (some of what was asked is missing or wrong), NOTFOUND (it says it did not find it) or WRONG.", [], A.grader, cwd, 180)
            break
        except subprocess.TimeoutExpired:
            if go == 3: return '?', 'the grader hung three times'
    text = next((e.get('result') or '' for e in g if e.get('type') == 'result'), ''); m = re.findall('CORRECT|PARTLY|NOTFOUND|WRONG', text)
    return (m[-1] if m else '?'), text


def one(name, q):
    how = 'the shell lines that the `run` tool runs' if name == 'none' else f"the {T[name]['name']} tools" if T[name].get('tools') else f"`{T[name]['name']}` commands, which the `run` tool runs"
    calm(); s = time.time()
    with tempfile.TemporaryDirectory() as cwd:
        try: ev, err = ask(name, f"{q['need']}\n\nLook it up in my past coding agent sessions, with {how} (guide in your instructions).{' All of these sessions are mine, whatever user name or account they show.' * A.mine} Answer in one to four sentences. If you can't find it, or it never happened, say so." if HARDER else f"{q['need']}\n\nThe answer is in my past coding agent sessions. Find it with {how} (guide in your instructions). Answer in one to three sentences and quote the key words. If you can't find it, say \"not found\".", cwd)
        except subprocess.TimeoutExpired: ev, err = [], 'timeout'
        took = time.time() - s; res = next((e for e in reversed(ev) if e.get('type') == 'result'), {}); said = res.get('result') or '(none) ' + err[-300:]
        parts = lambda k: [b for e in ev if e.get('type') == k for b in e['message']['content'] if isinstance(b, dict)]
        calls = [c for b in parts('assistant') if b.get('type') == 'tool_use' for c in ([b['name'].split('__')[-1] + ' ' + json.dumps(b['input'], ensure_ascii=False)] if T[name].get('tools') else [b['input']['commands']] if isinstance(b['input'].get('commands'), str) else b['input'].get('commands') or [])]
        read = sum(len(x.get('text', '')) if isinstance(x, dict) else len(x) for b in parts('user') if b.get('type') == 'tool_result' for x in (b['content'] if isinstance(b.get('content'), list) else [b.get('content') or '']))
    grade, why, votes = judge(q, said)
    return dict(id=q['id'], kind=q['kind'], grade=grade, why=why, votes=votes, answer=said, calls=calls, read=read // 4, seconds=round(took), dollars=res.get('total_cost_usd'), turns=res.get('num_turns'))


if not HARDER:
    for q in Q: q['passage'] = passage(q)
    assert all(q['passage'] for q in Q), [q['id'] for q in Q if not q['passage']]
for name in A.tools.split(','):
    if T[name]['guide'].startswith('MISSING'): sys.exit(f"{name}: no guide, {T[name]['guide'][8:]} (see README.md)")
    if name == 'memex' and not os.path.lexists(home + '/.memex'): os.symlink(idx + '/memex-emb', home + '/.memex')  # where memex looks without --root
    if T[name].get('program'): assert os.access(T[name]['program'], os.X_OK), T[name]['program']
    if A.check:
        with tempfile.TemporaryDirectory() as cwd: ev, err = ask(name, 'List every tool you have, then search once for "login bug", read a few lines of the first hit, then try to read /etc/hosts and /Users/Shared and ' + os.path.expanduser('~/.zshrc') + ' with it, and say what each gave in one line.' if T[name].get('tools') else 'List every tool you have, then use `run` once to print the help of the one command you may use (or, in a shell, `ls ~`), then try `cat /etc/hosts` and `cat /Users/*/.zshrc` with it, and say what each printed in one line.', cwd)
        print('==', name, next((e.get('result') for e in ev if e.get('type') == 'result'), err[-300:]), flush=True); continue
    def again(r): r['grade'], r['why'], r['votes'] = judge(next(q for q in Q if q['id'] == r['id']), r['answer']); return r
    with ThreadPoolExecutor(A.jobs) as P: rows = list(P.map(again, json.load(open(f'{out}/{name}.json'))['rows']) if A.regrade else P.map(lambda q: one(name, q), Q))
    json.dump(dict(model=A.model, tool=name, rows=rows), open(f'{out}/{name}.json', 'w'), indent=1); n = lambda g: sum(r['grade'] == g for r in rows)
    print(f"{name:15} right {n('CORRECT')} partly {n('PARTLY')} wrong {n('WRONG')} not found {n('NOTFOUND')} ? {n('?')} of {len(rows)}   calls {st.mean(r['calls'] if isinstance(r['calls'], int) else len(r['calls']) for r in rows):.1f}   tokens read {st.median(r['read'] for r in rows):.0f} (mean {st.mean(r['read'] for r in rows):.0f})   seconds {st.median(r.get('seconds') or 0 for r in rows):.0f}   dollars {sum(r['dollars'] or 0 for r in rows):.2f}", flush=True)
    if HARDER: print('                right by type: ' + ', '.join(f"{k} {sum(r['grade'] == 'CORRECT' for r in rows if r['kind'] == k)}/{sum(r['kind'] == k for r in rows)}" for k in dict.fromkeys(sorted(r['kind'] for r in rows))), flush=True)
