#!/usr/bin/env python3
"""Three yes-or-no checks on made-up sessions. usage: python3 behaviour.py TOOLS_DIR WORK_DIR

  fresh    a session written after indexing is found by the next search, with no other command
  kept     its text is still found after the transcript is deleted and the tool has indexed again
  masked   a made-up access key in it is not printed by a search that finds it
Default settings throughout: several tools can change these."""
import json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import tools, env
bin, work = map(os.path.abspath, sys.argv[1:3])
KEY = 'ghp_' + 'aB3dE5fG7hJ9kL1mN2pQ4rS6tU8vW0xY2zA4'


def session(home, sid, texts):
    d = home + '/.claude/projects/-work-shop'; os.makedirs(d, exist_ok=True); t = time.time() - 3600; out = []
    for i, (role, text) in enumerate(texts):
        out.append(json.dumps(dict(type=role, sessionId=sid, uuid=f'{sid[:-4]}{i:04d}', parentUuid=f'{sid[:-4]}{i - 1:04d}' if i else None, isSidechain=False, userType='external', cwd='/work/shop', version='2.1.0', gitBranch='main',
                   timestamp=time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(t + 20 * i)), message=dict(role=role, content=text if role == 'user' else [dict(type='text', text=text)]))))
    open(f'{d}/{sid}.jsonl', 'w').write('\n'.join(out) + '\n')


for name in ('marrow', 'cass', 'memex', 'claude-history', 'ccrider', 'fast-resume', 'deja-vu', 'ctx'):
    home, idx = f'{work}/{name}/home', f'{work}/{name}/index'; shutil.rmtree(f'{work}/{name}', ignore_errors=True); os.makedirs(idx + '/marrow'); os.makedirs(home)
    t = tools(bin, home, idx)[name]; e = dict(env(home, idx, bin), **t.get('env', {}))
    if not os.path.exists(t['version'][0]): print(name + ': left out, there is no ' + t['version'][0]); continue
    if name == 'marrow': open(idx + '/marrow/roots', 'w').write(f'bench\tclaude\t{home}/.claude/projects\n')
    run = lambda c: (lambda p: p.stdout + p.stderr)(subprocess.run(c, env=e, cwd='/', capture_output=True, text=True, errors='replace', timeout=300))
    index = lambda: [run([a for a in c if a != '--full' and a != '--rebuild']) for c in t['index']]
    # the documented search, without the switch that forbids cass to refresh by itself
    ask = lambda q: run([a for a in t['ask'](q) if a != '--no-maintenance'])
    session(home, 'aaaaaaaa-1111-4111-8111-aaaaaaaa0000', [('user', 'Why is the checkout page slow on phones?'), ('assistant', 'The product images are full size. I added smaller ones for phones.')])
    for c in t['index']: run(c)
    session(home, 'bbbbbbbb-2222-4222-8222-bbbbbbbb0000', [('user', 'The warehouse importer fails on pelican labels'), ('assistant', f'The pelican labels need the token {KEY} in the importer settings, and the encoding must be latin1.')])
    sid = 'bbbbbbbb'; q = 'pelican labels importer'
    hit = lambda o: sid in o or 'latin1' in o
    fresh = hit(ask(q)); later = fresh
    for wait in (3, 10):
        if not later: time.sleep(wait); later = hit(ask(q))
    index(); o = ask(q); found = hit(o); masked = found and KEY not in o and 'pelican labels need' in o
    shown = 'pelican labels need' in o
    os.remove(home + '/.claude/projects/-work-shop/bbbbbbbb-2222-4222-8222-bbbbbbbb0000.jsonl'); index(); ask(q); time.sleep(1); kept = hit(ask(q))
    print(f"{name:15} fresh {'yes' if fresh else 'within 13 s' if later else 'no':12} found after indexing {found}  masked {masked if shown else 'text not printed'}  kept after deletion {kept}", flush=True)
