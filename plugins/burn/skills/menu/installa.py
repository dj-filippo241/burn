#!/usr/bin/env python3
"""Installa il menu di BURN sul Mac. Si rilancia senza danni.

  python3 installa.py              copia il menu e crea l'app in ~/Applications
  python3 installa.py --dock       in più mette l'icona nel Dock (il Dock si riavvia)
  python3 installa.py --no-grazie  la persona non vuole il menu: BURN non lo propone più
  python3 installa.py --togli      sposta app e menu nel Cestino
"""
from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import menu  # noqa: E402

SEGNO = "Contents/Resources/burn-menu"   # dice che l'app l'ha creata questo script


def app_di(scelte: dict) -> Path:
    nome = "".join(c for c in scelte.get("nome") or "BURN" if c.isalnum() or c in " -_.").strip(" .") or "BURN"
    return Path.home() / "Applications" / f"{nome}.app"


def nel_cestino(p: Path) -> None:
    cestino = Path.home() / ".Trash"
    cestino.mkdir(exist_ok=True)
    shutil.move(str(p), str(cestino / f"{p.stem} {datetime.now():%Y-%m-%d %H.%M.%S}{p.suffix}"))


def crea_app(app: Path) -> None:
    if app.exists():
        if not (app / SEGNO).exists():
            sys.exit(f"{app} esiste già e non l'ha creata BURN: non la tocco. Scegli un altro nome per il menu.")
        shutil.rmtree(app)
    app.parent.mkdir(exist_ok=True)
    comando = f"clear; python3 {shlex.quote(str(menu.DATI / 'menu.py'))}; [ $? -eq 3 ] || exit"
    testo = comando.replace("\\", "\\\\").replace('"', '\\"')
    r = subprocess.run(["/usr/bin/osacompile", "-o", str(app), "-e", 'tell application "Terminal"',
                        "-e", f'do script "{testo}"', "-e", "activate", "-e", "end tell"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"App non creata: {r.stderr.strip()}")
    shutil.copyfile(QUI / "burn.icns", app / "Contents" / "Resources" / "applet.icns")
    (app / SEGNO).write_text("creata da /burn:menu\n", encoding="utf-8")
    subprocess.run(["/usr/bin/codesign", "--force", "-s", "-", str(app)], capture_output=True)   # l'icona cambia la firma
    os.utime(app)


def nel_dock(app: Path) -> None:
    ora = subprocess.run(["/usr/bin/defaults", "read", "com.apple.dock", "persistent-apps"], capture_output=True, text=True)
    if app.as_uri() in ora.stdout:
        print("L'icona è già nel Dock.")
        return
    tile = ("<dict><key>tile-data</key><dict><key>file-data</key><dict><key>_CFURLString</key>"
            f"<string>{app.as_uri()}/</string><key>_CFURLStringType</key><integer>15</integer></dict></dict></dict>")
    subprocess.run(["/usr/bin/defaults", "write", "com.apple.dock", "persistent-apps", "-array-add", tile], check=True)
    subprocess.run(["/usr/bin/killall", "Dock"], capture_output=True)
    print("L'icona è nel Dock.")


def main() -> None:
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo not in ("", "--dock", "--no-grazie", "--togli"):
        sys.exit(__doc__)
    stato, scelte = menu.leggi_json(menu.STATO), menu.leggi_json(menu.SCELTE)
    if modo == "--no-grazie":
        stato["invito"] = "no"
        menu.scrivi_json(menu.STATO, stato)
        print("Va bene: BURN non propone più il menu. Per averlo: /burn:menu")
        return
    if sys.platform != "darwin":
        sys.exit("Il menu funziona solo su Mac.")
    if modo == "--togli":
        app = Path(stato.get("app") or app_di(scelte))
        if (app / SEGNO).exists():
            nel_cestino(app)
        if menu.DATI.exists():
            nel_cestino(menu.DATI)
        menu.scrivi_json(menu.STATO, {"invito": "no"})
        print("App e menu sono nel Cestino. L'icona nel Dock si toglie trascinandola fuori.")
        return
    errori = menu.controlla(scelte) if scelte else [f"manca {menu.SCELTE}: prima l'intervista di /burn:menu"]
    if errori:
        sys.exit("\n".join(errori))
    menu.DATI.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(QUI / "menu.py", menu.DATI / "menu.py")
    app = app_di(scelte)
    crea_app(app)
    vecchia = Path(stato["app"]) if stato.get("app") else None
    if vecchia and vecchia != app and (vecchia / SEGNO).exists():   # il menu ha cambiato nome
        nel_cestino(vecchia)
        print(f"La vecchia app {vecchia.name} è nel Cestino: se era nel Dock, trascina fuori l'icona.")
    stato.setdefault("aggiornato", date.today().isoformat())   # il primo controllo fra una settimana
    stato["app"] = str(app)
    menu.scrivi_json(menu.STATO, stato)
    print(f"Il menu è pronto: {app}")
    if modo == "--dock":
        nel_dock(app)


if __name__ == "__main__":
    main()
