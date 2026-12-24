#!/usr/bin/env python3
"""An MCP server with one tool, `run`, for agents.py. Settings come as JSON in the variable ONLY:

  name     the command the agent types
  program  what runs for it; without one, `run` takes a shell line that can start only the programs in `also`
  also     other programs the sandbox lets start
  read     folders it may read besides the system's; everything else under /Users and /tmp is closed
  write    folders it may write to: the tool's own index
  env, cwd
  groups   a file that gets the process group of every command, so that agents.py can check that none is left

The limits are the Mac's own sandbox, so they also hold for what a program starts. No network.
"""
import json, os, queue, shlex, signal, subprocess, sys, threading
S = json.loads(os.environ['ONLY']); LIMIT = 60; NOW = []; CUT = 30000  # what Claude Code's own shell tool shows of one command


def profile():
    q = lambda p: json.dumps(os.path.realpath(p)); sub = lambda ps: ' '.join(f'(subpath {q(p)})' for p in ps)
    may = [S['program']] if S.get('program') else ['/bin/bash', '/bin/sh']
    ups, d = '', os.path.realpath(S['cwd'])  # getcwd needs to look at the parent folders
    while d != '/': d = os.path.dirname(d); ups += f' (literal {json.dumps(d)})'
    return ('(version 1)(allow default)(deny network*)(allow network* (local unix))'
            '(deny file-read-data (subpath "/Users") (subpath "/private/tmp") (subpath "/private/var/folders"))'
            f'(allow file-read-data {sub(S["read"] + S["write"] + may[:1])} {ups})'
            f'(deny file-write*)(allow file-write* (literal "/dev/null") {sub(S["write"])})'
            f'(deny process-exec*)(allow process-exec* {" ".join(f"(literal {q(p)})" for p in may + S.get("also", []))})')


def end(*_):
    """The agent is gone or was stopped: nothing it started may live on."""
    for g in NOW:
        try: os.killpg(g, signal.SIGKILL)
        except OSError: pass
    os._exit(0)


def run(line):
    if S.get('program'):
        try: w = shlex.split(line)
        except ValueError as e: return f'cannot read that command: {e}'
        if not w or w[0] != S['name']: return f"only `{S['name']}` can be run here, without a shell"
        cmd = [S['program']] + w[1:]
    else: cmd = ['/bin/bash', '-c', line]
    p = subprocess.Popen(['/usr/bin/sandbox-exec', '-p', profile()] + cmd, env=S['env'], cwd=S['cwd'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    NOW.append(p.pid)
    if S.get('groups'): open(S['groups'], 'a').write(f'{p.pid}\n')
    try: o = p.communicate(timeout=LIMIT)[0].decode('utf-8', 'replace')
    except subprocess.TimeoutExpired: o = f'(stopped after {LIMIT} s)'
    try: os.killpg(p.pid, signal.SIGKILL)  # also what a pipe left running
    except OSError: pass
    p.communicate(); NOW.remove(p.pid)
    return (o if len(o) <= CUT else o[:CUT] + f'\n(cut: {len(o)} characters in all)') or '(no output)'


if sys.argv[1:] == ['--serve']:  # the tool is an MCP server itself: put it in the same sandbox and step aside
    try: os.setsid()
    except OSError: pass
    open(S['groups'], 'a').write(f'{os.getpgid(0)}\n'); os.chdir(S['cwd'])
    os.execve('/usr/bin/sandbox-exec', ['sandbox-exec', '-p', profile(), S['program'], *S['args']], S['env'])
if len(sys.argv) > 1: print(run(sys.argv[1])); sys.exit()  # by hand: ONLY='{...}' onlytool.py 'COMMAND'
ABOUT = f"Runs one or more `{S['name']}` commands, one per item, and returns what they print. There is no shell: no pipes, no other programs." if S.get('program') else 'Runs one or more shell lines, one per item, and returns what they print. Pipes work. Only these programs start: ' + ', '.join(sorted({os.path.basename(p) for p in S['also']})) + '.'
signal.signal(signal.SIGTERM, end); signal.signal(signal.SIGHUP, end); lines = queue.Queue()
def listen():  # in a thread, so that the end of the agent is noticed while a command runs
    for l in sys.stdin: lines.put(l)
    end()
threading.Thread(target=listen, daemon=True).start()
while True:
    m = json.loads(lines.get()); i = m.get('id'); r = None
    if m['method'] == 'initialize': r = {'protocolVersion': m['params']['protocolVersion'], 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'only', 'version': '1'}}
    elif m['method'] == 'tools/list': r = {'tools': [{'name': 'run', 'description': ABOUT, 'inputSchema': {'type': 'object', 'properties': {'commands': {'type': 'array', 'items': {'type': 'string'}}}, 'required': ['commands']}}]}
    elif m['method'] == 'tools/call':
        c = m['params']['arguments'].get('commands') or []; c = [c] if isinstance(c, str) else c
        r = {'content': [{'type': 'text', 'text': '\n\n'.join((f'$ {x}\n' if len(c) > 1 else '') + run(x) for x in c)}]}
    if i is not None: print(json.dumps({'jsonrpc': '2.0', 'id': i, **({'result': r} if r is not None else {'error': {'code': -32601, 'message': 'unknown'}})}), flush=True)
