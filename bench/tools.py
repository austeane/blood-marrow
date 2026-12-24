"""The tools under test: how each is indexed and asked. Edit nothing else to add one.

Every entry has:
  index  commands that build the index from nothing, run in order and timed together
  store  folders whose size counts as the index
  models a downloaded model (folder in TOOLS_DIR/models) and where the tool looks for it; put in
         place before indexing, and left out of the index size
  env    variables for this tool alone
  heavy  runs a model while indexing without having it as a `models` entry
  ask    the command an agent would run by the tool's own docs; its output is what is counted and
         checked for the answer
  rank   the same search asking for more results in a form a script can read
  ids    finds session ids, best first, in what `rank` printed
  open   from what `ask` printed (and `rank`, where `ask` is not for scripts), the documented
         command to read around the first hit; None when the command line has none
"""
import json, re, shutil, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
UUID = r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'


def tail_id(path):
    """The session a path or id stands for: its UUID, or its bare file name when it has none."""
    m = re.findall(UUID, path or ''); return m[-1] if m else os.path.basename(path or '').replace('.jsonl', '') or None
def rows(o):
    out = []
    for l in o.split('\n'):
        try: out.append(json.loads(l))
        except ValueError: pass
    return out
def whole(o):
    try: return json.loads(o)
    except ValueError: return {}


def tools(bin, home, idx):
    py = [sys.executable, '-I', HERE + '/baseline.py']
    memex = [bin + '/memex/memex']
    quiet = ['--non-interactive', '--no-update-check']
    cass = [bin + '/cass/cass']
    em = ['node', bin + '/episodic/node_modules/episodic-memory/cli/episodic-memory.js']
    ch = [bin + '/chist/claude-history', 'agent', 'search']
    mxids = lambda o: [tail_id(r.get('source_path') or r.get('session_id')) for r in rows(o)]
    csids = lambda o: [tail_id(h.get('source_path')) for h in whole(o).get('hits', [])]
    chids = lambda o: re.findall(r'^conversation rank=\d+ .*?uuid=(\S+)', o, re.M)
    def mx_open(root):
        def f(o, _):
            m = re.search(r'record_id: "?(\S+?)"?$', o, re.M)
            return m and memex + ['context', '--record-id', m[1], '--before', '5', '--after', '5', '--root', root] + quiet
        return f
    def cs_open(o, _):
        h = (whole(o).get('hits') or [None])[0]
        return h and cass + ['view', h['source_path'], '--source', str(h['source_id']), '--conversation-id', str(h['conversation_id']), '--message-index', str(h['line_number']), '-C', '3', '--json']
    def ch_open(o, _):
        m = re.search(r'^read ref=(\S+) focus=(\S+) (.*)$', o, re.M)
        return m and ch[:2] + ['read', m[1], '--focus', m[2]] + ['--' + k for k in re.findall(r'(\S+)=true', m[3])]
    def mw_open(_, r):
        p = next((x['passages'][0] for x in whole(r) or [] if x['passages']), None)
        return p and [bin + '/marrow', 'show', tail_id(p['path'])[:8], str(p['line'])]
    def fn_open(o, _):
        m = re.search(r'^  → get (\S+) --from (\d+) --to (\d+)', o, re.M)
        return m and [bin + '/funes/funes', 'get', m[1], '--from', m[2], '--to', m[3]]
    def mx(root, mode):
        a = ['--root', root, '--mode', mode, '--unique-session'] + quiet
        return dict(ask=lambda q: memex + ['search', q, '--limit', '10', '--format', 'toon'] + a, rank=lambda q: memex + ['search', q, '--limit', '20', '--format', 'jsonl'] + a, ids=mxids, open=mx_open(root))
    def cs(mode, join=' '):
        a = ['--mode', mode, '--no-maintenance', '--robot']; j = lambda q: q if join == ' ' else join.join(re.findall(r'[\w./-]*\w', q))
        return dict(ask=lambda q: cass + ['search', j(q), '--limit', '5', '--max-tokens', '2000', '--fields', 'source_path,line_number,source_id,conversation_id,title,created_at,snippet'] + a, rank=lambda q: cass + ['search', j(q), '--limit', '100', '--fields', 'minimal'] + a, ids=csids, open=cs_open)
    def chs(mode):
        return dict(ask=lambda q: ch + [q, '--mode', mode, '--top', '5', '--all-kinds'], rank=lambda q: ch + [q, '--mode', mode, '--top', '20', '--no-budget', '--all-kinds'], ids=chids, open=ch_open)
    return {
        'marrow': dict(version=[bin + '/marrow', '--version'], index=[[bin + '/marrow', 'index']], store=[idx + '/marrow'],
                       ask=lambda q: [bin + '/marrow', q], rank=lambda q: [bin + '/marrow', '--json', '--limit', '20', q], ids=lambda o: [tail_id(r['path']) if r.get('path') else r['session'] for r in whole(o) or []], open=mw_open),
        'cass': dict(version=cass + ['--version'], index=[cass + ['index', '--full', '--json']], store=[idx + '/cass'], **cs('lexical')),
        # cass wants every word to match unless they are joined with OR, which its README documents
        'cass-or': dict(version=cass + ['--version'], index=[], store=[], **cs('lexical', ' OR ')),
        'cass-hybrid': dict(version=cass + ['--version'], index=[cass + ['index', '--full', '--semantic', '--json']], store=[idx + '/cass'], models={'cass': idx + '/cass/models'}, **cs('hybrid')),
        'memex': dict(version=memex + ['--version'], index=[memex + ['index', '--no-embeddings', '--only-source', 'claude', '--only-source', 'codex', '--root', idx + '/memex'] + quiet], store=[idx + '/memex'], **mx(idx + '/memex', 'lexical')),
        'memex-hybrid': dict(version=memex + ['--version'], index=[memex + ['index', '--embeddings', '--model', 'minilm', '--only-source', 'claude', '--only-source', 'codex', '--root', idx + '/memex-emb'] + quiet], store=[idx + '/memex-emb'], models={'memex': idx + '/memex-emb/embed-cache'}, **mx(idx + '/memex-emb', 'hybrid')),
        'claude-history': dict(version=ch[:1] + ['--version'], index=[ch + ['zzz', '--mode', 'lexical']], store=[home + '/.cache/claude-history'], **chs('lexical')),
        'claude-history-hybrid': dict(version=ch[:1] + ['--version'], index=[ch + ['zzz', '--mode', 'lexical'], ch[:1] + ['--generate-semantic-cache']], store=[home + '/.cache/claude-history'], models={'claude-history': home + '/.cache/claude-history/semantic/fastembed'}, **chs('hybrid')),
        'ccrider': dict(version=[bin + '/ccrider/ccrider', '--version'], index=[[bin + '/ccrider/ccrider', 'sync']], store=[home + '/.config/ccrider'],
                        ask=lambda q: [bin + '/ccrider/ccrider', 'search', q, '--limit', '10'], rank=lambda q: [bin + '/ccrider/ccrider', 'search', q, '--limit', '20'], ids=lambda o: [tail_id(x) for x in re.findall(r'^ID: (\S+)', o, re.M)]),
        'fast-resume': dict(version=[bin + '/fr/fr/fr', '--version'], index=[[bin + '/fr/fr/fr', '--rebuild', '--json', '--limit', '1', 'zzz']], store=[home + '/.cache/fast-resume'],
                            ask=lambda q: [bin + '/fr/fr/fr', '--json', '--limit', '10', q], rank=lambda q: [bin + '/fr/fr/fr', '--json', '--limit', '20', q], ids=lambda o: [tail_id(s['id']) for s in whole(o).get('sessions', [])]),
        # funes reads turns files, which its own converters make from the transcripts. 29 is the most hits it still reranks.
        'funes': dict(version=[bin + '/funes/funes', '--version'], index=[[HERE + '/convert_funes.sh', home, bin + '/funes/integrations', idx + '/funes-turns'], [bin + '/funes/funes', 'index', idx + '/funes-turns', '--yes']], store=[idx + '/funes', idx + '/funes-turns'], heavy=True, env=dict(HF_HOME=bin + '/models/funes'),  # not for all: it would move other tools' models too
                      ask=lambda q: [bin + '/funes/funes', 'recall', '--', q], rank=lambda q: [bin + '/funes/funes', 'recall', '--k', '29', '--', q], ids=lambda o: re.findall(r'^  → get (\S+) --from', o, re.M), open=fn_open),
        # installed from its GitHub tag with npm. `sync` is the command its README names first; `index --cleanup` keeps every session in memory until it has read them all. Its summaries would be written by Claude over the network; its README says search does not use them
        'episodic-memory': dict(version=em + ['--version'], index=[em + ['sync']], store=[idx + '/episodic'], heavy=True, env=dict(EPISODIC_MEMORY_CONFIG_DIR=idx + '/episodic', EPISODIC_MEMORY_SKIP_SUMMARIES='1', EPISODIC_MEMORY_DISABLE_AUTO_SYNC='1', CLAUDE_CONFIG_DIR=home + '/.claude'),
                                ask=lambda q: em + ['search', q], rank=lambda q: em + ['search', '--limit', '20', q], ids=lambda o: [tail_id(x) for x in re.findall(r'^ +Lines \d+-\d+ in (\S+)', o, re.M)]),
        # `recall` is what its skill tells agents to run; `search` can print JSON. It leaves out most of what subagents wrote unless DEJA_INCLUDE_SUBAGENTS is set
        'deja-vu': dict(version=[bin + '/deja/deja', 'version'], index=[[bin + '/deja/deja', 'index']], store=[home + '/.cache/deja'], env=dict(DEJA_OFFLINE='1', DEJA_NO_UPDATE_NOTICE='1'),
                        ask=lambda q: [bin + '/deja/deja', 'recall', q], rank=lambda q: [bin + '/deja/deja', 'search', '--limit', '20', '--json', '--', q], ids=lambda o: [tail_id(h['session'].get('path') or h['session']['id']) for h in whole(o).get('hits', [])]),
        # its background worker is turned off, so a search doesn't look for new sessions first
        'ctx': dict(version=[bin + '/ctx/ctx', '--version'], index=[[bin + '/ctx/ctx', 'index', 'mode', 'manual'], [bin + '/ctx/ctx', 'import', '--all', '--progress', 'none']], store=[idx + '/ctx'], env=dict(CTX_DATA_ROOT=idx + '/ctx'),
                    ask=lambda q: [bin + '/ctx/ctx', 'search', q, '--refresh', 'off'], rank=lambda q: [bin + '/ctx/ctx', 'search', q, '--refresh', 'off', '--format', 'json', '--limit', '20'], ids=lambda o: [tail_id(r.get('provider_session_id')) for r in whole(o).get('results', [])]),
        'ripgrep': dict(version=['rg', '--version'], index=[], store=[], ask=lambda q: py + [home, '5', q], rank=lambda q: py + [home, '20', q], ids=lambda o: [tail_id(l.split(' ')[1]) for l in o.split('\n') if l.startswith('== ')]),
    }


def env(home, idx, bin):
    """A clean environment: no tool sees the real home folder or an agent's session id."""
    return dict(HOME=home, PATH='/usr/bin:/bin:/usr/sbin:/opt/homebrew/bin:/usr/local/bin:' + ':'.join({os.path.dirname(p) for p in map(shutil.which, ('rg', 'jq', 'node')) if p}), TERM='dumb', LANG='en_US.UTF-8', **dict.fromkeys(('RAYON_NUM_THREADS', 'TOKIO_WORKER_THREADS', 'OMP_NUM_THREADS', 'GOMAXPROCS'), os.environ.get('THREADS', '3')),
                MARROW_HOME=idx + '/marrow', CASS_DATA_DIR=idx + '/cass', CASS_SKIP_UPDATE='1', CASS_IGNORE_SOURCES_CONFIG='1', CODING_AGENT_SEARCH_NO_UPDATE_PROMPT='1', CASS_SEMANTIC_EMBEDDER='minilm',
                FUNES_HOME=idx + '/funes', HF_HUB_DISABLE_IMPLICIT_TOKEN='1', DO_NOT_TRACK='1')
