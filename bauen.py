#!/usr/bin/env python3
"""Setzt die Dateien aus src/ zu finanzen/web/index.html zusammen.

python3 bauen.py          bauen
python3 bauen.py --pruefen  nur prüfen, ob die gebaute Seite zum Quellcode passt
"""
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent
SRC, ZIEL = WURZEL / "src", WURZEL / "finanzen" / "web" / "index.html"


def lies(pfad):
    return (SRC / pfad).read_text(encoding="utf-8")


def seite():
    teile = {
        "{{STIL}}": lies("stil.css"),
        "{{THEME}}": lies("kopf/theme.js"),
        "{{SICHT}}": lies("kopf/sicht.js"),
        "{{SPEICHER}}": lies("kopf/speicher.js"),
        "{{APP}}": "".join(p.read_text(encoding="utf-8") for p in sorted((SRC / "app").glob("*.js"))),
    }
    html = lies("index.html")
    for marke, inhalt in teile.items():
        if html.count(marke) != 1:
            sys.exit(f"{marke} fehlt in src/index.html oder kommt mehrfach vor")
        html = html.replace(marke, inhalt)
    return html


if __name__ == "__main__":
    neu = seite()
    if "--pruefen" in sys.argv:
        if ZIEL.read_text(encoding="utf-8") != neu:
            sys.exit("finanzen/web/index.html ist veraltet. Bitte python3 bauen.py ausführen.")
        print("Seite passt zum Quellcode")
    else:
        ZIEL.write_text(neu, encoding="utf-8")
        print(f"{ZIEL.relative_to(WURZEL)} gebaut, {len(neu.encode()) // 1024} KB")
