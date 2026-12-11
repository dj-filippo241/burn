"""Estrae i token dalle trascrizioni di Claude Code: una riga per messaggio, un riassunto per sessione.

Uso: python3 consumo.py dati.json [giorni]   (default: gli ultimi 90 giorni)
Il file dati.json lo leggono settimana.py, spreco.py e immagini.py.
"""
import json, os, glob, re, sys, datetime, collections

CONFIG = os.path.expanduser(os.environ.get('CLAUDE_CONFIG_DIR', '~/.claude'))
BASE = os.path.join(CONFIG, 'projects')
PROGETTI = os.path.expanduser(os.environ.get('PROJECTS_BASE', '~/Documents/ClaudeCode'))
# peso relativo sulla quota (prezzi API relativi: input 1, scrittura cache 1h 2, 5m 1.25, lettura cache 0.1, output 5)
W = dict(inp=1, cw1h=2, cw5m=1.25, cr=0.1, out=5)


def cifra(percorso):
    """Il nome che Claude Code dà alla cartella di un percorso: ogni carattere non alfanumerico diventa '-'."""
    return re.sub(r'[^A-Za-z0-9]', '-', percorso)


CASA, RADICE = cifra(os.path.expanduser('~')), cifra(PROGETTI)


def progetto(d):
    if d.startswith('-private-tmp') or d.startswith('-tmp'): return 'scratch'
    if d == RADICE: return 'progetti(radice)'
    if d.startswith(RADICE + '-'): return d[len(RADICE) + 1:]
    if d == CASA: return 'home'
    if d.startswith(CASA + '-'): return d[len(CASA) + 1:]
    return d


giorni = int(sys.argv[2]) if len(sys.argv) > 2 else 90
DAL = (datetime.date.today() - datetime.timedelta(days=giorni)).isoformat()

rows = []      # una riga per messaggio API
sessioni = collections.defaultdict(lambda: dict(prog=None, start=None, end=None, user=0, interr=0, toolerr=0, compact=0, apierr=0, sub=0, rifiutati=0))
for f in glob.glob(BASE + '/*/**/*.jsonl', recursive=True):
    rel = f[len(BASE) + 1:]
    pdir = rel.split('/')[0]
    sub = '/subagents/' in rel
    sid = rel.split('/')[1].replace('.jsonl', '')
    prog = progetto(pdir)
    visti = set()
    S = sessioni[sid]; S['prog'] = prog
    try:
        fh = open(f, errors='ignore')
    except OSError:
        continue
    for l in fh:
        try: d = json.loads(l)
        except ValueError: continue
        t = d.get('type'); ts = d.get('timestamp')
        if not ts or ts < DAL: continue
        if S['start'] is None or ts < S['start']: S['start'] = ts
        if S['end'] is None or ts > S['end']: S['end'] = ts
        if t == 'assistant':
            m = d.get('message', {}); u = m.get('usage')
            mid = m.get('id') or d.get('requestId')
            if not u or mid in visti: continue
            visti.add(mid)
            cc = u.get('cache_creation') or {}
            cw1 = cc.get('ephemeral_1h_input_tokens', 0) or 0
            cw5 = cc.get('ephemeral_5m_input_tokens', 0) or 0
            if not cc: cw5 = u.get('cache_creation_input_tokens', 0) or 0
            r = dict(sid=sid, prog=prog, sub=sub, model=(m.get('model') or '?'), ts=ts,
                     inp=u.get('input_tokens', 0) or 0, cw1h=cw1, cw5m=cw5,
                     cr=u.get('cache_read_input_tokens', 0) or 0, out=u.get('output_tokens', 0) or 0,
                     skill=d.get('attributionSkill'))
            r['peso'] = sum(r[k] * W[k] for k in W)
            rows.append(r)
            if sub: S['sub'] += r['peso']
        elif t == 'user' and not sub:
            m = d.get('message', {}); c = m.get('content')
            if isinstance(c, str):
                if '[Request interrupted' in c: S['interr'] += 1
                elif not c.startswith('<'): S['user'] += 1
            elif isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get('type') == 'tool_result' and b.get('is_error'):
                        S['toolerr'] += 1
                        txt = json.dumps(b.get('content'))[:400].lower()
                        if 'denied' in txt or 'rifiut' in txt or 'permission' in txt or 'blocked' in txt: S['rifiutati'] += 1
                    elif isinstance(b, dict) and b.get('type') == 'text':
                        tx = b.get('text', '')
                        if '[Request interrupted' in tx: S['interr'] += 1
                        elif not tx.startswith('<'): S['user'] += 1
        elif t == 'system':
            st = d.get('subtype', '')
            if 'compact' in st: S['compact'] += 1
            if 'error' in st: S['apierr'] += 1
        if d.get('isCompactSummary'): S['compact'] += 1

sessioni = {k: v for k, v in sessioni.items() if v['start']}
json.dump(dict(rows=rows, sessioni=sessioni), open(sys.argv[1], 'w'))
print(len(rows), 'messaggi API,', len(sessioni), 'sessioni dal', DAL)
