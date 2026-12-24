#!/usr/bin/env python3
"""Pick the passages that questions are written from. usage: python3 sample.py DATA_DIR OUT_DIR

Three kinds, one passage per session at most, chosen by a fixed random seed:
  agent   something the agent wrote (over 250 characters)
  person  something the person typed, however short, with what the agent had said just before
  output  a command and what it printed, 400 characters or more
"""
import json, glob, os, random, re, sys
HARNESS = re.compile(r'\s*(<(?!pasted)|\[Request|# AGENTS|Caveat|This session is being|\[Image|Base directory for this skill|API Error)')


def text(c):
    if isinstance(c, str): return c
    return '\n'.join(b.get('text', '') for b in c or [] if isinstance(b, dict) and b.get('type') in ('text', 'input_text', 'output_text'))


def events(path):
    """(line, kind, text) of a transcript, for Claude Code and Codex."""
    calls = {}
    for n, l in enumerate(open(path, encoding='utf-8', errors='replace'), 1):
        try: d = json.loads(l)
        except ValueError: continue
        k = d.get('type')
        if k in ('user', 'assistant') and isinstance(d.get('message'), dict) and not d.get('isMeta') and not d.get('isCompactSummary'):
            c = d['message'].get('content'); t = text(c)
            if t.strip() and not HARNESS.match(t): yield n, 'person' if k == 'user' and not d.get('isSidechain') else 'agent' if k == 'assistant' else 'brief', t
            for b in c if isinstance(c, list) else []:
                if b.get('type') == 'tool_use' and b.get('name') == 'Bash': calls[b['id']] = b['input'].get('command', '')
                if b.get('type') == 'tool_result' and b.get('tool_use_id') in calls: yield n, 'output', '$ ' + calls[b['tool_use_id']] + '\n' + text(b.get('content'))
        elif k == 'response_item':
            p = d['payload']; q = p.get('type')
            if q == 'message' and p.get('role') in ('user', 'assistant'):
                t = text(p.get('content'))
                if t.strip() and not HARNESS.match(t): yield n, 'person' if p['role'] == 'user' else 'agent', t
            elif q in ('function_call', 'custom_tool_call'): calls[p.get('call_id')] = str(p.get('arguments') or p.get('input'))
            elif q in ('function_call_output', 'custom_tool_call_output') and p.get('call_id') in calls:
                o = p.get('output'); yield n, 'output', '$ ' + calls[p['call_id']] + '\n' + (o if isinstance(o, str) else text(o))


def main():
    data, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); random.seed(20261222)
    files = sorted(glob.glob(data + '/home/.*/**/*.jsonl', recursive=True)); random.shuffle(files)
    want = {'agent': 34, 'person': 34, 'output': 32}; order = [k for k in want for _ in range(want[k])]; random.shuffle(order); got = []
    for f in files:
        if not order: break
        ev = list(events(f)); kind = order[-1]
        if len(ev) < 6: continue
        ok = [i for i, e in enumerate(ev) if e[1] == kind and (kind != 'agent' or len(e[2]) > 250) and (kind != 'output' or len(e[2]) > 400) and (kind != 'person' or i > 0)]
        if not ok: continue
        i = random.choice(ok); order.pop()
        ask = next((e[2] for e in reversed(ev[:i]) if e[1] == 'person'), '')
        before = next((e[2] for e in reversed(ev[:i]) if e[1] == 'agent'), '')
        t = ev[i][2]
        got.append(dict(id=len(got) + 1, kind=kind, session=os.path.basename(f)[:-6][-36:], line=ev[i][0], asked=ask[:700], before=before[-700:] if kind != 'agent' else '', text=t[:2600] + ('\n[...]\n' + t[-900:] if len(t) > 3500 else t[2600:])))
    json.dump(got, open(out + '/passages.json', 'w'), indent=1)
    with open(out + '/passages.txt', 'w') as o:
        for g in got: o.write(f"\n=================== PASSAGE {g['id']} ({g['kind']})\n--- the person had asked:\n{g['asked']}\n" + (f"--- the agent had just said:\n{g['before']}\n" if g['before'] else '') + f"--- THE PASSAGE:\n{g['text']}\n")
    print(len(got), {k: sum(g['kind'] == k for g in got) for k in want})


main()
