#!/usr/bin/env python3
"""Einmal-Skript: dünnt die Pfeil-Icons an Links und Knöpfen aus.

Vorher hing an fast jedem Link ein Pfeil, und der Pfeil nach rechts oben
(sonst das Zeichen für "verlässt die Seite") stand auch an internen Zielen.
Regel nach diesem Lauf:

  weg       Knopf "Kontakt" im Seitenkopf (.contact-button)
  weg       Textlinks mit internem Ziel (.text-link)
  weg       "Alle Leistungen im Überblick" im Menü (.nav-menu-all)
  tauschen  Knöpfe (.button) mit Pfeil nach rechts oben und internem Ziel
            oder mailto: bekommen den Pfeil nach rechts
  bleibt    Pfeil nach rechts oben an echten externen Links (http...)
  bleibt    Pfeil nach unten (Sprunglinks), Karussell-Knöpfe, Knöpfe mit
            Pfeil nach rechts, .mobile-sub-cta und die Menüeinträge ohne
            Klasse (ihr Pfeil erscheint erst beim Überfahren)

Das Menü selbst entsteht in _tools/nav.py; dort ist dieselbe Regel von Hand
nachgezogen, sonst schriebe build.py den alten Stand zurück.

Ein Element mit Pfeil, das in keine der Gruppen passt, bricht den Lauf mit
Rückgabewert 2 ab, ohne etwas zu schreiben.

Das Skript ist idempotent: Ein zweiter Lauf ändert nichts.

Aufruf:
  python _tools/einmal/pfeile.py --check          Probelauf, schreibt nichts
  python _tools/einmal/pfeile.py                  umstellen
  python _tools/einmal/pfeile.py --root <ordner>  anderer Website-Ordner

Rückgabewert: 0, wenn alles stimmt (bei --check: nichts mehr zu tun).
1, wenn --check noch Änderungen fände. 2 bei einem unbekannten Element.
"""
import argparse
import collections
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ELEMENT = re.compile(r"<(a|button)\b([^>]*)>(.*?)</\1>", re.S)
ICON = re.compile(
    r'\s*<svg class="icon" aria-hidden="true">\s*'
    r'<use href="[^"]*#(arrow-[a-z-]+)"\s*/>\s*</svg>',
    re.S,
)


def attribut(attrs, name):
    m = re.search(rf'\b{name}="([^"]*)"', attrs)
    return m.group(1) if m else ""


def einordnen(tag, attrs, pfeil):
    """Gibt (gruppe, aktion) zurück; aktion ist weg, tauschen oder bleibt."""
    klassen = attribut(attrs, "class").split()
    extern = attribut(attrs, "href").startswith(("http://", "https://"))
    if pfeil == "arrow-down":
        return "Sprunglink nach unten", "bleibt"
    if any(k.startswith("carousel-button") for k in klassen):
        return "Karussell-Knopf", "bleibt"
    if "contact-button" in klassen:
        return "Kontakt im Seitenkopf", "weg"
    if "nav-menu-all" in klassen:
        return "Alle Leistungen im Menü", "weg"
    if "text-link" in klassen:
        if extern:
            return "Textlink extern", "bleibt"
        return "Textlink intern", "weg"
    if "button" in klassen:
        if pfeil == "arrow-up-right" and not extern:
            return "Knopf mit Pfeil nach rechts oben", "tauschen"
        return "Knopf", "bleibt"
    if "mobile-sub-cta" in klassen:
        return "Anfrage im Mobilmenü", "bleibt"
    if tag == "a" and not klassen:
        return "Menüeintrag", "bleibt"
    return None, None


def bearbeite(text, datei, zaehler, unbekannt):
    def ersetze(m):
        tag, attrs, inhalt = m.group(1), m.group(2), m.group(3)
        icons = list(ICON.finditer(inhalt))
        if not icons:
            return m.group(0)
        if len(icons) > 1:
            unbekannt.append(f"{datei}: mehrere Pfeile in {m.group(0)[:90]!r}")
            return m.group(0)
        icon = icons[0]
        gruppe, aktion = einordnen(tag, attrs, icon.group(1))
        if gruppe is None:
            unbekannt.append(f"{datei}: {m.group(0)[:90]!r}")
            return m.group(0)
        zaehler[(gruppe, aktion)] += 1
        if aktion == "weg":
            inhalt = inhalt[: icon.start()] + inhalt[icon.end():]
        elif aktion == "tauschen":
            neu = icon.group(0).replace("#arrow-up-right", "#arrow-right")
            inhalt = inhalt[: icon.start()] + neu + inhalt[icon.end():]
        return f"<{tag}{attrs}>{inhalt}</{tag}>"

    return ELEMENT.sub(ersetze, text)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="Probelauf, schreibt nichts")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    args = ap.parse_args()
    root = Path(args.root)

    zaehler = collections.Counter()
    unbekannt = []
    neu = {}
    for pfad in sorted(root.glob("*.html")):
        alt = pfad.read_bytes().decode("utf-8")  # Zeilenenden bleiben, wie sie sind
        text = bearbeite(alt, pfad.name, zaehler, unbekannt)
        if text != alt:
            neu[pfad] = text

    for (gruppe, aktion), n in sorted(zaehler.items(), key=lambda x: (x[0][1], x[0][0])):
        print(f"{aktion:9} {n:4}  {gruppe}")
    if unbekannt:
        print("\nNicht einzuordnen, nichts geschrieben:")
        for zeile in unbekannt:
            print("  " + zeile)
        return 2
    print(f"\n{len(neu)} Dateien {'wären zu ändern' if args.check else 'geändert'}.")
    if args.check:
        return 1 if neu else 0
    for pfad, text in neu.items():
        pfad.write_bytes(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
