#!/usr/bin/env python3
"""Il menu di BURN: un tasto per ogni progetto, le routine e la quota, nel Terminale del Mac.

Le scelte della persona stanno in menu.json (lo scrive la routine /burn:menu dopo l'intervista).
installa.py copia questo file accanto a menu.json, in ~/.local/share/burn, e crea l'app.

  python3 menu.py                apre il menu
  python3 menu.py --mostra       stampa la schermata ed esce
  python3 menu.py --scopri       elenca i progetti e le lettere proposte (JSON), senza scrivere
  python3 menu.py --controlla    verifica menu.json
  python3 menu.py --aggiorna     cerca subito la versione nuova del plugin

Una volta a settimana, se la persona ha detto sì ("aggiorna": true), il menu aggiorna il plugin da
GitHub e poi sé stesso. Le scelte in menu.json restano come sono.
Uscita: 0 chiude la finestra, 3 (tasto «!») lascia il Terminale normale.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import string
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

DATI = Path(os.path.expanduser(os.environ.get("BURN_MENU") or "~/.local/share/burn"))
SCELTE, STATO = DATI / "menu.json", DATI / "stato.json"
CONFIG = Path(os.path.expanduser(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude"))
BASE = os.environ.get("PROJECTS_BASE") or "~/Documents/ClaudeCode"
GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
OGNI = 7   # giorni fra due controlli della versione

# tasto, nome, nota, solo nel giorno delle routine
ROUTINE = [
    ("s", "spunto", "almeno cinque idee nuove, poi l'intervista", True),
    ("k", "costi", "quanto hai consumato e come spendere meno", True),
    ("e", "errori", "gli errori che tornano e cosa li ferma", True),
    ("f", "sgombero", "i file fatti con Claude che non servono più", True),
    ("t", "termini", "le parole tecniche che Claude usa con te", False),
    ("d", "ripasso", "i todo aperti, controllati e spiegati", False),
    ("p", "parliamo", "una conversazione senza progetto", False),
]
FISSI = {"c", "m", "a", "q"} | {r[0] for r in ROUTINE}
# Le minuscole libere, poi le maiuscole (Maiusc + lettera) per chi ha tanti progetti.
LIBERE = [x for x in string.ascii_lowercase if x not in FISSI] + list(string.ascii_uppercase)
G, T, R, F = "\033[1m", "\033[2m", "\033[7m", "\033[0m"   # grassetto, tenue, inverso, fine


# ---------- scelte e stato ----------

def leggi_json(f: Path) -> dict:
    try:
        dati = json.loads(f.read_text(encoding="utf-8"))
        return dati if isinstance(dati, dict) else {}
    except (OSError, ValueError):
        return {}


def scrivi_json(f: Path, dati: dict) -> None:
    f.parent.mkdir(parents=True, exist_ok=True)
    prova = f.with_suffix(".nuovo")
    prova.write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prova.replace(f)


def base(scelte: dict) -> Path:
    return Path(os.path.expanduser(scelte.get("base") or BASE))


def percorso(scelte: dict, nome: str) -> Path:
    p = (scelte.get("progetti", {}).get(nome) or {}).get("percorso")
    return Path(os.path.expanduser(p)) if p else base(scelte) / nome


def cartelle(scelte: dict) -> list[str]:
    """I progetti che esistono: le cartelle con git nella base, più quelle aggiunte con un percorso."""
    b = base(scelte)
    nomi = {c.name for c in b.iterdir() if c.is_dir() and (c / ".git").exists()} if b.is_dir() else set()
    nomi |= {n for n, p in scelte.get("progetti", {}).items() if p.get("percorso") and percorso(scelte, n).is_dir()}
    return sorted(nomi - set(scelte.get("nascosti", [])), key=str.lower)


def assegna(scelte: dict, nomi: list[str]) -> list[str]:
    """Dà una lettera ai progetti che non ce l'hanno: prima una del nome, poi una libera.
    Le lettere già date non cambiano mai. Restituisce i progetti nuovi."""
    progetti = scelte.setdefault("progetti", {})
    nascosti = set(scelte.get("nascosti", []))   # un progetto nascosto non tiene occupata la lettera
    occupate = {p.get("lettera") for n, p in progetti.items() if n not in nascosti}
    nuovi = []
    for n in nomi:
        if (progetti.get(n) or {}).get("lettera"):
            continue
        libera = next((x for x in list(n.lower()) + LIBERE if x in LIBERE and x not in occupate), None)
        if libera:
            occupate.add(libera)
            progetti.setdefault(n, {})["lettera"] = libera
            nuovi.append(n)
    return nuovi


def controlla(scelte: dict) -> list[str]:
    errori, viste = [], {}
    if not isinstance(scelte.get("progetti", {}), dict):
        return ["«progetti» deve essere un oggetto: nome della cartella -> scelte"]
    for n, p in scelte.get("progetti", {}).items():
        if n in scelte.get("nascosti", []):
            continue
        x = p.get("lettera")
        if x and x not in LIBERE:
            errori.append(f"{n}: «{x}» non si può usare (occupata da una funzione, o non è una lettera sola)")
        elif x and x in viste:
            errori.append(f"{n} e {viste[x]} hanno la stessa lettera «{x}»")
        viste[x] = n
        if p.get("percorso") and not percorso(scelte, n).is_dir():
            errori.append(f"{n}: la cartella {p['percorso']} non c'è")
    for g in list(scelte.get("in_cima", {})) + [scelte.get("giorno_routine") or "venerdì"]:
        if g not in GIORNI:
            errori.append(f"«{g}» non è un giorno ({', '.join(GIORNI)})")
    return errori


# ---------- dati ----------

def plugin(nome: str) -> dict:
    """La voce del plugin installato (cartella e versione), {} se non c'è."""
    voci = leggi_json(CONFIG / "plugins" / "installed_plugins.json").get("plugins", {}).get(nome) or []
    return voci[0] if voci else {}


def pulisci(testo: str, n: int = 60) -> str:
    testo = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", str(testo)).strip()
    return testo if len(testo) <= n else testo[: n - 1].rstrip() + "…"


def slug(nome: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-")


def prossimi_passi() -> dict:
    """slug del progetto -> (data, prossimo passo), dall'indice degli handoff di Arturo."""
    righe = {}
    try:
        testo = (CONFIG / "data" / "handoffs" / "INDEX.md").read_text(encoding="utf-8")
    except OSError:
        return righe
    for r in testo.splitlines():
        celle = [c.strip() for c in r.strip().strip("|").split("|")]
        if len(celle) < 5 or not re.match(r"\d{4}-\d{2}-\d{2}", celle[2]):
            continue
        nome = celle[0].split(" — ")[0]
        if nome not in righe or celle[2] > righe[nome][0]:
            righe[nome] = (celle[2], celle[4])
    return righe


def scadenze() -> list[str]:
    """I todo di Arturo scaduti o in scadenza entro 7 giorni."""
    cartella = plugin("arturo@arturo").get("installPath")
    arturo = Path(cartella) / "bin" / "arturo" if cartella else None
    if not arturo or not arturo.exists():
        return []
    try:
        r = subprocess.run([sys.executable, str(arturo), "todo", "--json"], capture_output=True, text=True, timeout=5)
        gruppi = json.loads(r.stdout).get("gruppi", [])
    except (OSError, subprocess.SubprocessError, ValueError, AttributeError):
        return []
    limite = (date.today() + timedelta(days=7)).isoformat()
    voci = sorted((t["scadenza"], t.get("titolo", "")) for g in gruppi for t in g.get("todo", [])
                  if t.get("scadenza") and t["scadenza"] <= limite)
    oggi = date.today().isoformat()
    righe = []
    for s, titolo in voci[:6]:
        quando = "scaduto" if s < oggi else "oggi" if s == oggi else f"{s[8:10]}/{s[5:7]}"
        righe.append(f"{G}{quando}{F} · {pulisci(titolo)}")
    if len(voci) > 6:
        righe.append(f"{T}e altre {len(voci) - 6}{F}")
    return righe


def quota() -> str:
    """La quota come l'ha vista la barra di Arturo; vuota se non c'è o è vecchia."""
    dati, ora, pezzi = leggi_json(CONFIG / "cache" / "statusline" / "quota.json"), datetime.now(), []
    for chiave, nome in (("settimana", "settimana"), ("cinque_ore", "5 ore")):
        q = dati.get(chiave) or {}
        pct, reset = q.get("pct"), q.get("resets")
        if isinstance(pct, (int, float)) and isinstance(reset, (int, float)) and reset > ora.timestamp():
            fine = datetime.fromtimestamp(reset)
            quando = f"a {GIORNI[fine.weekday()]} alle {fine:%H:%M}" if chiave == "settimana" else f"alle {fine:%H:%M}"
            pezzi.append(f"{nome} {pct:.0f}% fino {quando}")
    return " · ".join(pezzi)


# ---------- aggiornamento settimanale ----------

def novita(prima: str, dopo: str) -> str:
    """Le righe di NOVITA.md per la versione nuova."""
    if prima == dopo:
        return ""
    try:
        testo = (Path(plugin("burn@burn")["installPath"]) / "NOVITA.md").read_text(encoding="utf-8")
    except (OSError, KeyError):
        return ""
    m = re.search(rf"^## {re.escape(dopo)}\b.*?\n(.*?)(?=^## |\Z)", testo, re.M | re.S)
    return m.group(1).strip() if m else ""


def aggiorna() -> tuple[bool, str]:
    """Aggiorna il plugin da GitHub e la copia del menu. (menu cambiato, messaggio)."""
    stato = leggi_json(STATO)
    stato["tentativo"] = date.today().isoformat()
    scrivi_json(STATO, stato)
    prima = plugin("burn@burn").get("version", "")
    for comando in (["claude", "plugin", "marketplace", "update", "burn"], ["claude", "plugin", "update", "burn@burn"]):
        try:
            r = subprocess.run(comando, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError) as e:
            return False, f"Aggiornamento non riuscito ({e.__class__.__name__}): riprovo domani."
        if r.returncode:
            righe = (r.stderr or r.stdout).strip().splitlines()
            return False, f"Aggiornamento non riuscito: {pulisci(righe[-1] if righe else '?', 90)}. Riprovo domani."
    voce = plugin("burn@burn")
    dopo = voce.get("version", "")
    cambiato = False
    nuovo = Path(voce.get("installPath", "")) / "skills" / "menu" / "menu.py"
    mio = DATI / "menu.py"
    if nuovo.is_file() and mio.is_file() and nuovo.read_bytes() != mio.read_bytes():
        try:
            compile(nuovo.read_text(encoding="utf-8"), str(nuovo), "exec")   # un file rotto non sostituisce quello buono
        except (SyntaxError, ValueError) as e:
            return False, f"Il menu nuovo è rotto ({e.__class__.__name__}): tengo quello di prima."
        prova = mio.with_suffix(".nuovo")
        shutil.copyfile(nuovo, prova)
        prova.replace(mio)
        cambiato = True
    stato["aggiornato"] = date.today().isoformat()
    scrivi_json(STATO, stato)
    if prima == dopo:
        return cambiato, f"BURN è già all'ultima versione ({dopo or '?'})."
    testo = novita(prima, dopo)
    return cambiato, f"BURN aggiornato dalla {prima} alla {dopo}." + (f"\n{testo}" if testo else "")


def tocca_aggiornare(scelte: dict) -> bool:
    if not scelte.get("aggiorna"):
        return False
    stato, oggi = leggi_json(STATO), date.today()
    if stato.get("tentativo") == oggi.isoformat():
        return False
    try:
        return (oggi - date.fromisoformat(stato.get("aggiornato", ""))).days >= OGNI
    except ValueError:
        return True


# ---------- schermo ----------

def voce(tasto: str, nome: str, nota: str = "") -> None:
    print(f"  {G}{tasto}{F}  {nome}" + (f"  {T}{nota}{F}" if nota else ""))


def routine_di_oggi(scelte: dict) -> list[tuple]:
    giorno = scelte.get("giorno_routine")
    return [r for r in ROUTINE if not r[3] or not giorno or GIORNI[date.today().weekday()] == giorno]


def schermata(scelte: dict, avviso: str = "") -> dict[str, str]:
    """Stampa il menu. Restituisce tasto -> progetto."""
    ora, nomi = datetime.now(), cartelle(scelte)
    cima = scelte.get("in_cima", {}).get(GIORNI[ora.weekday()])
    nomi.sort(key=lambda n: n != cima)
    print(f"\n  {R}{G} {pulisci(scelte.get('nome') or 'BURN', 30)} {F}  {GIORNI[ora.weekday()]} {ora:%d/%m, %H:%M}\n")
    if avviso:
        print("  " + avviso.replace("\n", "\n  ") + "\n")
    righe = scadenze()
    if righe:
        print(f"  {G}Scadenze{F}")
        for r in righe:
            print(f"    {r}")
        print()
    q = quota()
    if q:
        print(f"  {G}Quota{F}  {q}\n")
    passi, tasti = prossimi_passi(), {}
    if not nomi:
        print(f"  {T}Nessun progetto con git in {base(scelte)}{F}")
    for n in nomi:
        p = scelte["progetti"].get(n) or {}
        giorno, passo = passi.get(slug(n), ("", ""))
        nota = f"{giorno[8:10]}/{giorno[5:7]} · {pulisci(passo, 56)}" if giorno else ""
        if p.get("lettera"):
            tasti[p["lettera"]] = n
        voce(p.get("lettera") or " ", pulisci(p.get("etichetta") or n, 40), nota)
    print(f"\n  {T}Routine{F}")
    for tasto, nome, nota, _ in routine_di_oggi(scelte):
        voce(tasto, nome, nota)
    print()
    voce("c", "Claude senza progetto")
    voce("m", "cambia il menu", "nomi, lettere, progetti nascosti")
    voce("a", "aggiorna adesso")
    voce("q", "chiudi")
    return tasti


def leggi_tasto(prompt: str) -> str:
    print(prompt, end="", flush=True)
    if not sys.stdin.isatty():
        riga = sys.stdin.readline()
        return riga.strip()[:1] if riga else "q"
    import termios
    import tty
    fd = sys.stdin.fileno()
    vecchio = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        tasto = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, vecchio)
    print(tasto if tasto.strip() else "")
    return tasto


def apri(cartella: Path, prompt: str) -> str:
    """Claude in una finestra nuova del Terminale; il menu resta aperto. Restituisce l'errore, se c'è."""
    comando = f"cd {shlex.quote(str(cartella))} && claude" + (f" {shlex.quote(prompt)}" if prompt else "")
    testo = comando.replace("\\", "\\\\").replace('"', '\\"')
    script = f'tell application "Terminal"\ndo script "{testo}"\nactivate\nend tell'
    try:
        r = subprocess.run(["/usr/bin/osascript", "-e", script], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        return f"Finestra non aperta: {e.__class__.__name__}"
    return f"Finestra non aperta: {pulisci(r.stderr, 120)}" if r.returncode else ""


def cartella_routine(scelte: dict) -> Path:
    lab = Path(os.path.expanduser(os.environ.get("BURN_LAB") or "~/Documents/ClaudeCode/burn"))
    return next((c for c in (lab, base(scelte)) if c.is_dir()), Path.home())


def menu() -> int:
    avviso = ""
    while True:
        scelte = leggi_json(SCELTE)
        if not scelte:
            print("Il menu non è ancora configurato. In Claude Code scrivi /burn:menu")
            return 3
        errori = controlla(scelte)
        if errori:
            print("Il menu ha un problema. In Claude Code scrivi /burn:menu\n  " + "\n  ".join(errori))
            return 3
        if tocca_aggiornare(scelte):
            print(f"\n  {T}Controllo della settimana: cerco la versione nuova di BURN…{F}", flush=True)
            cambiato, avviso = aggiorna()
            if cambiato:   # riparte col file nuovo, che mostra l'avviso
                os.environ["BURN_AVVISO"] = avviso
                os.execv(sys.executable, [sys.executable, str(DATI / "menu.py")])
        avviso = avviso or os.environ.pop("BURN_AVVISO", "")
        nuovi = assegna(scelte, cartelle(scelte))
        if nuovi:
            scrivi_json(SCELTE, scelte)
            avviso = (avviso + "\n" if avviso else "") + "Progetti nuovi nel menu: " + ", ".join(nuovi)
        if sys.stdout.isatty():
            print("\033[2J\033[H", end="")
        tasti = schermata(scelte, avviso)
        avviso = ""
        t = leggi_tasto("\n  Premi un tasto: ")
        if t not in tasti:   # con Blocco maiuscole «Q» vale «q»
            t = t.lower()
        if t == "q":
            return 0
        if t == "!":
            return 3
        if t in tasti:
            avviso = apri(percorso(scelte, tasti[t]), "/inizio")
        elif t == "c":
            avviso = apri(Path.home(), "")
        elif t == "m":
            avviso = apri(cartella_routine(scelte), "/burn:menu")
        elif t == "a":
            print(f"\n  {T}Cerco la versione nuova di BURN…{F}", flush=True)
            cambiato, avviso = aggiorna()
            if cambiato:
                os.environ["BURN_AVVISO"] = avviso
                os.execv(sys.executable, [sys.executable, str(DATI / "menu.py")])
        else:
            nome = next((r[1] for r in routine_di_oggi(scelte) if r[0] == t), "")
            if nome:
                avviso = apri(cartella_routine(scelte), f"/burn:{nome}")


def main() -> int:
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    scelte = leggi_json(SCELTE)
    if modo == "--scopri":
        nomi = cartelle(scelte)
        nuovi = assegna(scelte, nomi)
        passi = prossimi_passi()
        print(json.dumps({
            "configurato": SCELTE.exists(), "base": str(base(scelte)), "lettere_occupate": sorted(FISSI),
            "nuovi": nuovi, "nascosti": scelte.get("nascosti", []),
            "progetti": [{"cartella": n, **scelte["progetti"].get(n, {}), "ultimo_handoff": passi.get(slug(n), ("",))[0]}
                         for n in nomi]}, ensure_ascii=False, indent=2))
        return 0
    if modo == "--controlla":
        errori = controlla(scelte) if scelte else [f"{SCELTE} manca o non è JSON valido"]
        print("\n".join(errori) or "menu.json: a posto")
        return 1 if errori else 0
    if modo == "--mostra":
        assegna(scelte, cartelle(scelte))
        schermata(scelte)
        return 0
    if modo == "--aggiorna":
        print(aggiorna()[1])
        return 0
    if modo:
        print(__doc__)
        return 2
    return menu()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print()
        sys.exit(0)
