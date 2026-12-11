"""Spreco della settimana: sessioni senza commit, letture ripetute, agenti, ripartenze a freddo.

Uso: python3 spreco.py dati.json [dal AAAA-MM-GG]   (dati.json da consumo.py; default: gli ultimi 7 giorni)
Le immagini con lo stesso nome lette più volte sono anteprime rifatte, non letture ripetute: escono a parte.
"""
import json, os, glob, sys, collections, subprocess, datetime

D = json.load(open(sys.argv[1])); R = D['rows']; S = D['sessioni']
DAL = sys.argv[2] if len(sys.argv) > 2 else (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
M = 1e6
CONFIG = os.path.expanduser(os.environ.get('CLAUDE_CONFIG_DIR', '~/.claude'))
BASE = os.path.join(CONFIG, 'projects')
PROG = os.path.expanduser(os.environ.get('PROJECTS_BASE', '~/Documents/ClaudeCode'))
EXT = ('.png', '.jpg', '.jpeg', '.pdf', '.webp')

peso = collections.Counter(); sub = collections.Counter(); freddo = collections.Counter()
for r in R:
    if r['ts'] < DAL: continue
    peso[r['sid']] += r['peso']
    if r['sub']: sub[r['sid']] += r['peso']
    if not r['sub'] and (r['cw1h'] + r['cw5m']) > 50_000: freddo[r['sid']] += 1
tot = sum(peso.values())
if not tot:
    sys.exit(f'Nessun messaggio dal {DAL}.')

repo = {}
if os.path.isdir(PROG):
    for d in os.listdir(PROG):
        if os.path.isdir(os.path.join(PROG, d, '.git')):
            repo[d.lower().replace('_', '-').replace('.', '-')] = os.path.join(PROG, d)


def commits(prog, a, b):
    p = repo.get((prog or '').lower().replace('_', '-'))
    if not p: return None
    out = subprocess.run(['git', '-C', p, 'log', '--all', f'--since={a}', f'--until={b}', '--format=%h'],
                         capture_output=True, text=True).stdout.split()
    return len(out)


letture = {}; agenti = {}
for f in glob.glob(BASE + '/*/*.jsonl'):
    sid = os.path.basename(f)[:-6]
    if sid not in peso: continue
    rd = collections.Counter(); ag = 0
    for l in open(f, errors='ignore'):
        if '"tool_use"' not in l: continue
        try: d = json.loads(l)
        except ValueError: continue
        for b in (d.get('message', {}).get('content') or []):
            if not isinstance(b, dict) or b.get('type') != 'tool_use': continue
            if b['name'] == 'Read': rd[b['input'].get('file_path', '')] += 1
            if b['name'] in ('Agent', 'Task'): ag += 1
    letture[sid] = rd; agenti[sid] = ag

righe = []
for sid, v in peso.items():
    s = S.get(sid, {})
    if not s.get('start'): continue
    a = s['start']; b = (datetime.datetime.fromisoformat(s['end'].replace('Z', '+00:00')) + datetime.timedelta(minutes=20)).isoformat()
    rd = letture.get(sid, collections.Counter())
    righe.append(dict(sid=sid[:8], prog=s['prog'], start=a[:16], peso=round(v / M, 1), msg=s.get('user', 0),
                      commit=commits(s['prog'], a, b), freddo=freddo[sid],
                      rip=sum(n - 1 for p, n in rd.items() if n > 1 and not p.lower().endswith(EXT)),
                      read=sum(rd.values()), ag=agenti.get(sid, 0), sub=round(sub[sid] / M, 1),
                      compact=s.get('compact', 0)))
righe.sort(key=lambda r: -r['peso'])
print(f'peso tot dal {DAL}: {tot/M:.1f} M, sessioni {len(righe)}')
zero = [r for r in righe if r['commit'] == 0]
nore = [r for r in righe if r['commit'] is None]
print(f"senza commit: {len(zero)} sessioni, {sum(r['peso'] for r in zero):.1f} M ({100*sum(r['peso'] for r in zero)/(tot/M):.0f} %)")
print(f"progetto senza repository: {len(nore)} sessioni, {sum(r['peso'] for r in nore):.1f} M")
print('--- le 25 sessioni più pesanti')
for r in righe[:25]:
    print(r)
cnt = collections.Counter()
for rd in letture.values():
    for p, n in rd.items():
        if n > 1: cnt[p.replace(os.path.expanduser('~'), '~')] += n - 1
testo = sum(n for p, n in cnt.items() if not p.lower().endswith(EXT))
print(f'letture ripetute di testo: {testo}; immagini rilette (anteprime rifatte, non spreco): {sum(cnt.values()) - testo}')
print('file di testo più riletti:', [(p, n) for p, n in cnt.most_common(20) if not p.lower().endswith(EXT)][:8])
print('agenti (chiamate):', sum(agenti.values()), '· peso subagenti', round(sum(sub.values()) / M, 1), 'M')
print('ripartenze a freddo:', sum(freddo.values()))
