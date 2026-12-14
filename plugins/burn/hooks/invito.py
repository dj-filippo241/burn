#!/usr/bin/env python3
"""All'avvio di una sessione: se il menu di BURN non c'è ancora, Claude lo propone.

Al massimo una volta al giorno, finché la persona non crea il menu o dice di no.
Un guasto qui non deve mai fermare la sessione: esce sempre con 0.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date
from pathlib import Path


def main() -> None:
    dati = Path(os.path.expanduser(os.environ.get("BURN_MENU") or "~/.local/share/burn"))
    if sys.platform != "darwin" or (dati / "menu.json").exists():
        return
    stato_file = dati / "stato.json"
    try:
        stato = json.loads(stato_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stato = {}
    oggi = date.today().isoformat()
    if stato.get("invito") in ("no", oggi):
        return
    stato["invito"] = oggi
    dati.mkdir(parents=True, exist_ok=True)
    stato_file.write_text(json.dumps(stato) + "\n", encoding="utf-8")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": (
        "Il plugin BURN è installato, ma la persona non ha ancora il suo menu. In fondo alla prima risposta "
        "aggiungi una riga: «BURN · Vuoi crearti il tuo menu? Un tasto per ogni progetto, cinque minuti: "
        "scrivi **menu**, oppure **niente menu**». Se risponde sì, usa la skill burn:menu. Se risponde no, "
        "segui «Se la persona non lo vuole» della stessa skill. La proposta non ferma il lavoro che ha chiesto."
    )}}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print(f"burn, invito al menu: {e}", file=sys.stderr)
    sys.exit(0)
