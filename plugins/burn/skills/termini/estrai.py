"""Quaderno dei termini: estrae i testi di Claude e le domande della persona dalle trascrizioni.

Uso: python3 estrai.py <cartella-uscita> [dal AAAA-MM-GG]
  -> <uscita>/corpus/<progetto>.txt   i testi di Claude, una riga per risposta (data TAB testo)
  -> <uscita>/domande.txt             le domande della persona: «cos'è», «cosa vuol dire», «spiegami»…
Default: gli ultimi 90 giorni.
"""
import json, glob, os, re, sys, collections, datetime

CONFIG = os.path.expanduser(os.environ.get('CLAUDE_CONFIG_DIR', '~/.claude'))
PROGETTI = os.path.expanduser(os.environ.get('PROJECTS_BASE', '~/Documents/ClaudeCode'))
out = sys.argv[1]
DAL = sys.argv[2] if len(sys.argv) > 2 else (datetime.date.today() - datetime.timedelta(days=90)).isoformat()
DOMANDA = re.compile(r"(cos'?è|cosa (vuol|significa)|che vuol dire|cosa sono|non (ho )?capi|che cos|spiegami|cosa intendi"
                     r"|what is|what does|explain)", re.I)


def cifra(percorso):
    return re.sub(r'[^A-Za-z0-9]', '-', percorso)


RADICE, CASA = cifra(PROGETTI), cifra(os.path.expanduser('~'))


def progetto(d):
    if d == RADICE: return 'generale'
    if d.startswith(RADICE + '-'): return d[len(RADICE) + 1:]
    if d == CASA: return 'home'
    return d.replace(CASA + '-', '')


testi = collections.defaultdict(list); domande = []
for f in glob.glob(os.path.join(CONFIG, 'projects') + '/*/*.jsonl'):
    p = progetto(f.split('/')[-2])
    if 'private-tmp' in p or 'prova-' in f: continue
    for line in open(f, errors='ignore'):
        try: d = json.loads(line)
        except ValueError: continue
        ts = d.get('timestamp', '')[:10]
        if ts < DAL: continue
        c = d.get('message', {}).get('content')
        if d.get('type') == 'assistant' and isinstance(c, list):
            for x in c:
                if isinstance(x, dict) and x.get('type') == 'text' and x.get('text'):
                    testi[p].append(ts + '\t' + x['text'].replace('\n', ' '))
        elif d.get('type') == 'user' and not d.get('isMeta'):
            if isinstance(c, list):
                c = ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
            if isinstance(c, str) and len(c) < 400 and not c.startswith('<') and 'Base directory' not in c and DOMANDA.search(c):
                domande.append(f"{ts} | {p} | {c.replace(chr(10), ' ')[:300]}")

os.makedirs(os.path.join(out, 'corpus'), exist_ok=True)
for p, l in testi.items():
    open(os.path.join(out, 'corpus', p + '.txt'), 'w').write('\n'.join(l))
open(os.path.join(out, 'domande.txt'), 'w').write('\n'.join(sorted(set(domande))))
print(len(testi), 'progetti,', sum(map(len, testi.values())), 'risposte di Claude,', len(set(domande)), 'domande, dal', DAL)
