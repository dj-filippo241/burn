"""Errori della settimana: estrae i messaggi della persona e gli errori degli strumenti degli ultimi 7 giorni.

Uso: python3 errori.py <cartella-uscita> [AAAA-MM-GGTHH:MM]  ->  utente.txt, errori.txt
Legge le trascrizioni di CLAUDE_CONFIG_DIR (default ~/.claude). Per un secondo account aggiungi la
sua cartella con BURN_ALTRE_CONFIG=~/.claude-lavoro (più cartelle separate da ':').
Le sessioni con 'prova-' nel nome restano fuori.
"""
import json, glob, os, re, sys, datetime

DA = sys.argv[2] if len(sys.argv) > 2 else (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M")
PROGETTI = os.path.expanduser(os.environ.get('PROJECTS_BASE', '~/Documents/ClaudeCode'))
configs = [os.environ.get('CLAUDE_CONFIG_DIR', '~/.claude')] + [c for c in os.environ.get('BURN_ALTRE_CONFIG', '').split(':') if c]


def cifra(percorso):
    return re.sub(r'[^A-Za-z0-9]', '-', percorso)


RADICE, CASA = cifra(PROGETTI) + '-', cifra(os.path.expanduser('~')) + '-'
limite = datetime.datetime.strptime(DA[:10], "%Y-%m-%d").timestamp() - 86400
righe_u, righe_e = [], []
for i, conf in enumerate(configs):
    radice = os.path.join(os.path.expanduser(conf), 'projects')
    acc = os.path.basename(os.path.expanduser(conf).rstrip('/')).lstrip('.') or str(i)
    for f in glob.glob(radice + "/*/*.jsonl"):
        if "prova-" in f or os.path.getmtime(f) < limite:
            continue
        prog = os.path.basename(os.path.dirname(f)).replace(RADICE, "").replace(CASA, "")
        sid = os.path.basename(f)[:8]
        tool_in = {}
        for line in open(f, errors="ignore"):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ts = d.get("timestamp", "")
            c = (d.get("message") or {}).get("content")
            if d.get("type") == "assistant" and isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        tool_in[b["id"]] = (b["name"], json.dumps(b.get("input"), ensure_ascii=False)[:160])
            if ts < DA or d.get("type") != "user" or d.get("isSidechain") or d.get("isMeta"):
                continue
            testa = f"{ts[:16]} {acc} {prog} {sid} | "
            if isinstance(c, str):
                if "<system-reminder>" in c or c.startswith("Caveat") or c.startswith("<local-command"):
                    continue
                righe_u.append(testa + c.replace("\n", " ⏎ ")[:400])
            elif isinstance(c, list):
                for b in c:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "text" and "<system-reminder>" not in b.get("text", ""):
                        righe_u.append(testa + b["text"].replace("\n", " ⏎ ")[:400])
                    if b.get("type") == "tool_result" and b.get("is_error"):
                        cc = b.get("content")
                        if isinstance(cc, list):
                            cc = " ".join(x.get("text", "") for x in cc if isinstance(x, dict))
                        nome, inp = tool_in.get(b.get("tool_use_id"), ("?", ""))
                        righe_e.append(testa + f"{nome} {inp} || " + str(cc).replace("\n", " ⏎ ")[:300])
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "utente.txt"), "w").write("\n".join(sorted(righe_u)))
open(os.path.join(out, "errori.txt"), "w").write("\n".join(sorted(righe_e)))
print(len(righe_u), "messaggi tuoi,", len(righe_e), "errori degli strumenti, dal", DA)
