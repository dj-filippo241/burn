"""Tabella settimanale del consumo, coi commit di tutti i progetti e i todo chiusi di Arturo.

Uso: python3 consumo.py dati.json && python3 settimana.py dati.json [dal AAAA-MM-GG]
Default: le ultime 8 settimane.
"""
import json, os, glob, sys, datetime, collections, subprocess

M = 1e6
FREDDO = 50_000          # scrittura in cache oltre cui la risposta ricarica la sessione da capo
GRANDE = 400_000         # contesto "sopra 400k"
BROWSER = ('yab-browser', 'yab_browser', 'claude-in-chrome', 'Claude_Browser')
RITUALI = ('inizio', 'fine')
CONFIG = os.path.expanduser(os.environ.get('CLAUDE_CONFIG_DIR', '~/.claude'))
PROGETTI = os.path.expanduser(os.environ.get('PROJECTS_BASE', '~/Documents/ClaudeCode'))

D = json.load(open(sys.argv[1])); R = D['rows']; S = D['sessioni']
DAL = sys.argv[2] if len(sys.argv) > 2 else (datetime.date.today() - datetime.timedelta(weeks=8)).isoformat()


def wk(ts):
    d = datetime.date.fromisoformat(ts[:10])
    return (d - datetime.timedelta(days=d.weekday())).isoformat()


# sessioni che usano il browser: un tool_use con uno di quei nomi
browser = set()
for f in glob.glob(os.path.join(CONFIG, 'projects') + '/*/*.jsonl'):
    sid = os.path.basename(f)[:-6]
    try:
        with open(f, errors='ignore') as fh:
            for l in fh:
                if '"tool_use"' not in l or not any(b in l for b in BROWSER):
                    continue
                try:
                    c = json.loads(l).get('message', {}).get('content')
                except ValueError:
                    continue
                if isinstance(c, list) and any(isinstance(b, dict) and b.get('type') == 'tool_use'
                                               and any(x in (b.get('name') or '') for x in BROWSER) for b in c):
                    browser.add(sid); break
    except OSError:
        pass

A = collections.defaultdict(collections.Counter)
giorni = collections.defaultdict(set)
for r in R:
    if r['ts'][:10] < DAL:
        continue
    w = wk(r['ts']); a = A[w]
    giorni[w].add(r['ts'][:10])
    ctx = r['inp'] + r['cr'] + r['cw1h'] + r['cw5m']
    a['peso'] += r['peso']; a['msg'] += 1; a['ctx'] += ctx
    if r['sub']: a['sub'] += r['peso']
    if ctx > GRANDE: a['grande'] += 1
    if not r['sub'] and r['cw1h'] + r['cw5m'] > FREDDO: a['freddo'] += 1
    if r['sid'] in browser and not r['sub']: a['browser'] += r['peso']
    sk = (r.get('skill') or '').split(':')[-1]
    if sk in RITUALI: a['rituali'] += r['peso']

U = collections.defaultdict(collections.Counter)
for sid, s in S.items():
    if not s['start'] or s['start'][:10] < DAL:
        continue
    u = U[wk(s['start'])]
    if s['user'] > 0: u['sess'] += 1
    if sid in browser and s['user'] > 0: u['sessb'] += 1
    for k in ('user', 'toolerr', 'rifiutati'):
        u[k] += s[k]

C = collections.defaultdict(collections.Counter)
if os.path.isdir(PROGETTI):
    for p in sorted(os.listdir(PROGETTI)):
        p = os.path.join(PROGETTI, p)
        if not os.path.isdir(os.path.join(p, '.git')):
            continue
        out = subprocess.run(['git', '-C', p, 'log', '--all', f'--since={DAL}', '--format=%ad', '--date=short'],
                             capture_output=True, text=True).stdout.split()
        for d in out:
            C[wk(d)][os.path.basename(p)] += 1

T = collections.Counter()
eventi = os.path.join(CONFIG, 'data', 'todo', 'eventi.jsonl')   # l'archivio dei todo di Arturo
if os.path.exists(eventi):
    for l in open(eventi, errors='ignore'):
        try:
            e = json.loads(l)
        except ValueError:
            continue
        if e.get('tipo') == 'stato' and (e.get('dati') or {}).get('stato') == 'fatto':
            T[wk(e['ts'])] += 1

if not A:
    sys.exit(f'Nessun messaggio dal {DAL}.')

print('| Settimana | Peso (M) | Giorni | Al giorno (M) | Subagenti | Contesto medio | Sopra 400k | Ripartenze a freddo '
      '| Messaggi tuoi | Sessioni | Col browser | Peso browser | Rituali | Commit | Todo chiusi | Peso per commit (M) '
      '| Comandi falliti | Rifiuti |')
print('|' + '---|' * 18)
for w in sorted(A):
    a, u = A[w], U[w]; com = sum(C[w].values()); g = len(giorni[w])
    print(f"| {w[8:]}/{int(w[5:7])} | {a['peso']/M:.0f} | {g} | {a['peso']/M/g:.0f} | {100*a['sub']/a['peso']:.0f} % "
          f"| {a['ctx']/a['msg']/1000:.0f}k | {100*a['grande']/a['msg']:.0f} % | {a['freddo']} | {u['user']} | {u['sess']} "
          f"| {u['sessb']} | {100*a['browser']/a['peso']:.0f} % | {100*a['rituali']/a['peso']:.0f} % | {com} | {T[w]} "
          f"| {a['peso']/M/max(com,1):.2f} | {u['toolerr']} | {u['rifiutati']} |")

ult = sorted(A)[-1]
print(f'\ncommit per progetto, settimana {ult}:', dict(C[ult].most_common()))
PP = collections.Counter(); SP = collections.Counter()
for r in R:
    if wk(r['ts']) == ult:
        PP[r['prog']] += r['peso']; SP[r['sid']] += r['peso']
tot = sum(PP.values())
print('progetti (% peso):', [(p, round(100*v/tot)) for p, v in PP.most_common(8)])
print('sessioni più pesanti:')
for sid, v in SP.most_common(8):
    s = S.get(sid, {})
    print(f"  {sid[:8]} {s.get('prog')} {(s.get('start') or '')[:16]} {v/M:.1f} M ({100*v/tot:.0f} %) "
          f"msg {s.get('user')} browser {'sì' if sid in browser else 'no'} rifiuti {s.get('rifiutati')}")
