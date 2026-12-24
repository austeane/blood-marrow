#!/usr/bin/env python3
"""Lay out recall-eval's funes-memory set (Hugging Face, Apache-2.0) as Claude Code and Codex files.

usage: uv run --with pyarrow python3 get_recall_eval.py DATA_DIR

240 questions about 139 sessions, written by the benchmark's authors and asked as written:
https://huggingface.co/datasets/huggingface/recall-eval. The set carries messages, not the agents'
own files, so this script writes each message back as one record in its agent's format. The 7 pi
sessions are written as Claude Code, since not every tool reads pi.
"""
import json, os, re, sys, uuid, urllib.request, datetime
import pyarrow.parquet as pq
REV = 'd2ae06c020a1e5b2ee07534b4ddc4b15ca4838aa'
URL = f'https://huggingface.co/datasets/huggingface/recall-eval/resolve/{REV}/funes-memory/'
data = os.path.abspath(sys.argv[1]); home = data + '/home'; os.makedirs(data + '/raw', exist_ok=True)
for f in ('questions.jsonl', 'traces.parquet'):
    if not os.path.exists(f'{data}/raw/{f}'): urllib.request.urlretrieve(URL + f, f'{data}/raw/{f}')


def text(c): return c if isinstance(c, str) else '\n'.join(b.get('text', '') for b in c or [] if isinstance(b, dict))
def shown(m):
    """What a message says: its text, and what it passed to tools (some answers are commit messages)."""
    return '\n'.join([text(m.get('content'))] + [k['function']['arguments'] if isinstance(k['function']['arguments'], str) else ' '.join(str(v) for v in k['function']['arguments'].values()) for k in m.get('tool_calls') or []])
def words(t): return re.findall(r'\w+', re.sub(r'\\[ntr"]', ' ', t).lower())


def claude(sid, cwd, i, m, ts):
    r, t = m['role'], text(m.get('content')); base = dict(sessionId=sid, uuid=str(uuid.uuid5(uuid.NAMESPACE_OID, f'{sid}{i}')), parentUuid=str(uuid.uuid5(uuid.NAMESPACE_OID, f'{sid}{i - 1}')) if i else None, isSidechain=False, userType='external', cwd=cwd, version='2.1.0', gitBranch='main', timestamp=ts)
    if r == 'assistant':
        c = [dict(type='thinking', thinking=m['reasoning_content'], signature='')] if m.get('reasoning_content') else []
        if t: c.append(dict(type='text', text=t))
        for k in m.get('tool_calls') or []:
            a = k['function']['arguments']; c.append(dict(type='tool_use', id=k['id'], name=k['function']['name'], input=a if isinstance(a, dict) else {'input': a}))
        return dict(base, type='assistant', message=dict(id=f'msg_{i}', type='message', role='assistant', model='claude', content=c))
    if r == 'tool': return dict(base, type='user', message=dict(role='user', content=[dict(type='tool_result', tool_use_id=m.get('tool_call_id'), content=t)]))
    return dict(base, type='user', isMeta=r == 'system', message=dict(role='user', content=t))


def codex(sid, cwd, i, m, ts):
    r, t = m['role'], text(m.get('content')); out = []; item = lambda **p: out.append(dict(timestamp=ts, type='response_item', payload=p))
    if r == 'tool': item(type='function_call_output', call_id=m.get('tool_call_id'), output=t)
    elif r == 'assistant':
        if m.get('reasoning_content'): item(type='reasoning', summary=[dict(type='summary_text', text=m['reasoning_content'])])
        if t: item(type='message', role='assistant', content=[dict(type='output_text', text=t)])
        for k in m.get('tool_calls') or []:
            a = k['function']['arguments']; item(type='function_call', name=k['function']['name'], arguments=a if isinstance(a, str) else json.dumps(a), call_id=k['id'])
    else:
        item(type='message', role='developer' if r == 'system' else 'user', content=[dict(type='input_text', text=t)])
        if r == 'user': out.append(dict(timestamp=ts, type='event_msg', payload=dict(type='user_message', message=t)))
    return out


sessions = {}
for r in pq.read_table(data + '/raw/traces.parquet').to_pylist():
    ms = r['messages'] if isinstance(r['messages'], list) else json.loads(r['messages']); ms = [json.loads(m) if isinstance(m, str) else m for m in ms]
    tr = json.loads(r['trace']) if isinstance(r['trace'], str) else r['trace']; sid = r['session_id']; sessions[sid] = ms
    cwd = re.sub('-', '/', tr[0]['workdir'].replace('-dev-', '/dev/')); at = lambda i: tr[min(len(tr) - 1, i * len(tr) // len(ms))]['ts']
    if r['harness'] == 'codex':
        out = [dict(timestamp=at(0), type='session_meta', payload=dict(id=sid, timestamp=at(0), cwd=cwd, originator='codex_cli_rs', cli_version='0.140.0', source='cli', model_provider='openai'))]
        for i, m in enumerate(ms): out += codex(sid, cwd, i, m, at(i))
        p = f"{home}/.codex/sessions/{at(0)[:10].replace('-', '/')}/rollout-{at(0)[:19].replace(':', '-')}-{sid}.jsonl"
    else:
        out = [claude(sid, cwd, i, m, at(i)) for i, m in enumerate(ms)]; p = f"{home}/.claude/projects/{re.sub('[^A-Za-z0-9]', '-', cwd)}/{sid}.jsonl"
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in out))
    s = datetime.datetime.fromisoformat(tr[-1]['ts'].replace('Z', '+00:00')).timestamp(); os.utime(p, (s, s))

# A message counts as shown when eight words in a row that only answering messages hold are on screen.
W = {q['id']: q for q in map(json.loads, open(os.path.dirname(os.path.abspath(__file__)) + '/recall_eval_words.jsonl'))}  # written from the questions alone
N = 8; Q = [json.loads(l) for l in open(data + '/raw/questions.jsonl')]
gold = {(g['session_id'], g['message']) for q in Q for g in q['gold']}; owner = {}
for sid, ms in sessions.items():
    for i, m in enumerate(ms):
        w = words(shown(m))
        for j in range(len(w) - N + 1): owner.setdefault(hash(tuple(w[j:j + N])), set()).add((sid, i))
with open(data + '/questions.jsonl', 'w') as f:
    for q in Q:
        g = {(x['session_id'], x['message']) for x in q['gold']}; st = []
        for sid, i in g:
            w = words(shown(sessions[sid][i]))
            st += [' '.join(w[j:j + N]) for j in range(len(w) - N + 1) if owner[hash(tuple(w[j:j + N]))] <= g] or ([' '.join(w)] if 2 < len(w) < N else [])
        f.write(json.dumps(dict(id=q['id'], kind=q['kind'], sessions=sorted({s for s, _ in g}), short=W[q['id']]['short'], words=W[q['id']]['words'], sentence=q['question'], stretches=st), ensure_ascii=False) + '\n')
print(len(sessions), 'sessions,', len(Q), 'questions,', sum(not json.loads(l)['stretches'] for l in open(data + '/questions.jsonl')), 'without a stretch of their own')
