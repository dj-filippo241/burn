"""Peso delle sessioni con immagini (Read di png, jpg, pdf e screenshot) e contesto medio.

Uso: python3 immagini.py dati.json [dal AAAA-MM-GG]   (default: gli ultimi 7 giorni)
"""
import json, os, glob, collections, sys, datetime

D = json.load(open(sys.argv[1])); R = D['rows']; S = D['sessioni']
DAL = sys.argv[2] if len(sys.argv) > 2 else (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
CONFIG = os.path.expanduser(os.environ.get('CLAUDE_CONFIG_DIR', '~/.claude'))
EXT = ('.png', '.jpg', '.jpeg', '.webp', '.pdf')

peso = collections.Counter(); ctx = collections.defaultdict(list)
for r in R:
    if r['ts'] < DAL or r['sub']: continue
    peso[r['sid']] += r['peso']; ctx[r['sid']].append(r['cr'] + r['cw1h'] + r['cw5m'] + r['inp'])
tot = sum(peso.values())
if not tot:
    sys.exit(f'Nessun messaggio dal {DAL}.')

img = {}
for f in glob.glob(os.path.join(CONFIG, 'projects') + '/*/*.jsonl'):
    sid = os.path.basename(f)[:-6]
    if sid not in peso: continue
    n = 0
    for l in open(f, errors='ignore'):
        if '"tool_use"' not in l: continue
        try: d = json.loads(l)
        except ValueError: continue
        for b in d.get('message', {}).get('content') or []:
            if not isinstance(b, dict) or b.get('type') != 'tool_use': continue
            if b['name'] == 'Read' and b['input'].get('file_path', '').lower().endswith(EXT): n += 1
            if 'screenshot' in b['name']: n += 1
    img[sid] = n

for soglia in (10, 20):
    g = [s for s in peso if img.get(s, 0) >= soglia]
    print(f'sessioni con almeno {soglia} immagini: {len(g)}, {sum(peso[s] for s in g)/1e6:.1f} M, '
          f'{100*sum(peso[s] for s in g)/tot:.0f} % del peso')


def media(ss):
    v = [x for s in ss for x in ctx[s]]
    return round(sum(v) / len(v) / 1e3) if v else 0


g = [s for s in peso if img.get(s, 0) >= 10]; n = [s for s in peso if img.get(s, 0) < 10]
print('contesto medio con immagini', media(g), 'k; senza', media(n), 'k')
print('peso per messaggio tuo: con', round(sum(peso[s] for s in g) / max(1, sum(S[s]['user'] for s in g)) / 1e3),
      'k; senza', round(sum(peso[s] for s in n) / max(1, sum(S[s]['user'] for s in n)) / 1e3), 'k')
print('immagini tot', sum(img.values()))
