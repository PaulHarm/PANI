#!/usr/bin/env python3
"""Einmal-Skript: Abschlussrunde Dezember 2026, DE und EN gleich.

  1. Miethaus: neues Titelbild (weißes Jugendstil-Mietshaus, Bleibtreustraße 20)
     anstelle der Backsteinwand im Hinterhof, samt Vorschaubild und Nachweis.
  2. Hausverwaltung verkaufen: Titelbereich mit Foto wie auf den anderen
     Leistungsseiten, die sieben Überzeilen und die drei kleinen Zeilen über
     den Zusagen entfallen.

Die Bilddateien erzeugt `_tools/varianten.py`.

Das Skript ist idempotent: Ein zweiter Lauf ändert nichts. Passt eine erwartete
Stelle nicht, bricht es mit Rückgabewert 2 ab, ohne zu schreiben.

Aufruf:
  python _tools/einmal/abschluss.py --check   Probelauf, schreibt nichts
  python _tools/einmal/abschluss.py           umstellen
"""
import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

A = ' target="_blank" rel="noopener"'
C = "https://commons.wikimedia.org/wiki/File:"
HOCHKANT = "(max-width: 800px) max(100vw, 500px), 48vw"
QUER = "(max-width: 800px) 100vw, max(48vw, min(90vh, 960px))"

MIET = {
    "stamm": "miethaus-jugendstil-bleibtreustrasse",
    "masse": (1280, 979),
    "seite": C + "Charlottenburg_Bleibtreustra%C3%9Fe_20.jpg",
    "alt": {
        "de": "Weiße Jugendstilfassade eines Berliner Mietshauses mit Erkern und Balkonen, davor Bäume im Frühjahr, Bleibtreustraße, Berlin-Charlottenburg",
        "en": "White Art Nouveau facade of a Berlin apartment building with bay windows and balconies, spring trees in front, Bleibtreustrasse, Berlin-Charlottenburg",
    },
}
VERK = {
    "stamm": "verkaufen-altbau-carmerstrasse",
    "masse": (1280, 853),
    "seite": C + "Berlin_-_Mietshaus_Carmerstra%C3%9Fe_2.jpg",
    "alt": {
        "de": "Verzierte helle Altbaufassade mit Balkonen vor blauem Himmel, Carmerstraße, Berlin-Charlottenburg",
        "en": "Ornate pale period facade with balconies against a blue sky, Carmerstrasse, Berlin-Charlottenburg",
    },
}


def bildblock(bild, sprache, sizes, position, einzug="        "):
    zeilen = ",\n".join(f"{einzug}      assets/{bild['stamm']}-{b}.webp {b}w" for b in (480, 800, 1280, 1920))
    return (
        f'<picture><source sizes="{sizes}" srcset="\n{zeilen}\n{einzug}    " type="image/webp">\n'
        f'{einzug}  <img fetchpriority="high" class="hero-photo" src="assets/{bild["stamm"]}.jpg" alt="{bild["alt"][sprache]}" '
        f'width="{bild["masse"][0]}" height="{bild["masse"][1]}" decoding="async" style="object-position: {position}"></picture>'
    )


def nachweis(seite, name, lizenz, lizenzurl, sprache):
    zusatz = "bearbeitet" if sprache == "de" else "modified"
    return f'<a href="{seite}"{A}>{name}</a>, <a href="{lizenzurl}"{A}>{lizenz}</a>, {zusatz}'


def miethaus(name, text, fehler):
    sprache = "en" if name.startswith("en") else "de"
    if MIET["stamm"] in text:
        return text
    block = re.search(r"<picture>.*?</picture>", text, re.S)
    if not block or "miethaus-hinterhof-kopenhagener" not in block.group(0):
        fehler.append(f"{name}: Bildblock nicht wie erwartet")
        return text
    text = text.replace(block.group(0), bildblock(MIET, sprache, QUER, "center 30%"), 1)
    text = text.replace("assets/social/miethaus-hinterhof-kopenhagener.jpg", f"assets/social/{MIET['stamm']}.jpg")
    text, n = re.subn(
        r'<meta content="[^"]*" property="og:image:alt">',
        f'<meta content="{MIET["alt"][sprache]}" property="og:image:alt">',
        text,
        count=1,
    )
    alt_nachweis = re.search(r'<a href="[^"]*Hinterhof_Kopenhagener[^"]*"[^>]*>Ansgar Koreng</a>, <a [^>]*>CC BY 3\.0 DE</a>, \w+', text)
    if n != 1 or not alt_nachweis:
        fehler.append(f"{name}: Vorschaubild oder Nachweis nicht wie erwartet")
        return text
    neu = nachweis(MIET["seite"], "Peter Kuley", "CC BY-SA 3.0", "https://creativecommons.org/licenses/by-sa/3.0/", sprache)
    return text.replace(alt_nachweis.group(0), neu, 1)


def verkaufen(name, text, fehler):
    sprache = "en" if name.startswith("en") else "de"
    # Überzeilen der Abschnitte und die kleinen Zeilen über den drei Zusagen.
    text = re.sub(r'\s*<span class="eyebrow">[^<]*</span>', "", text)
    text = re.sub(r'\s*<span class="about-fact-label">[^<]*</span>', "", text)
    if 'class="hero detail-hero"' in text:
        return text
    kopf = re.search(r'<header class="page-intro" id="top">\s*<div class="wrap">(.*?)</div>\s*</header>', text, re.S)
    if not (kopf and "<body>" in text and "<h1>" in kopf.group(1) and 'class="button"' in kopf.group(1)):
        fehler.append(f"{name}: Kopf der Seite nicht wie erwartet")
        return text
    innen = kopf.group(1).rstrip()
    innen = innen.replace("<h1>", '<h1 id="page-title">', 1).replace('class="button"', 'class="button button-light"', 1)
    hinweis = "Berliner Stadtansicht, kein Referenzobjekt" if sprache == "de" else "Berlin city view, not a managed property"
    neu_kopf = (
        f'<section class="hero detail-hero" id="top" aria-labelledby="page-title">\n'
        f'        {bildblock(VERK, sprache, QUER, "45% center")}\n'
        f'        <div class="wrap hero-content">{innen}\n        </div>\n'
        f'        <span class="hero-caption">{hinweis}</span>\n      </section>'
    )
    text = text.replace(kopf.group(0), neu_kopf, 1)
    text = text.replace("<body>", '<body class="detail-page">', 1)
    wort = "Stadtansicht" if sprache == "de" else "City view"
    eintrag = (
        f'<span class="footer-credit">{wort}:\n            '
        + nachweis(VERK["seite"], "Fred Romero", "CC BY 2.0", "https://creativecommons.org/licenses/by/2.0/", sprache)
        + "</span>"
    )
    zeile = re.search(r"(<span>© PANI Hausverwaltung, Berlin</span>)(\s*)(</div>)", text)
    if not zeile:
        fehler.append(f"{name}: Fußzeile nicht wie erwartet")
        return text
    einzug = zeile.group(2)
    return text.replace(zeile.group(0), f"{zeile.group(1)}{einzug}  {eintrag}{einzug}{zeile.group(3)}", 1)


SEITEN = {
    "miethaus.html": miethaus,
    "en-miethaus.html": miethaus,
    "hausverwaltung-verkaufen.html": verkaufen,
    "en-sell-your-company.html": verkaufen,
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="Probelauf, schreibt nichts")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    args = ap.parse_args()
    root = Path(args.root)
    fehler, neu = [], {}
    for name, funktion in SEITEN.items():
        pfad = root / name
        alt = pfad.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in alt else "\n"
        text = funktion(name, alt.replace("\r\n", "\n"), fehler).replace("\n", nl)
        if text != alt:
            neu[pfad] = text
    if fehler:
        print("Nichts geschrieben:")
        for zeile in fehler:
            print("  " + zeile)
        return 2
    print(f"{len(neu)} Dateien {'wären zu ändern' if args.check else 'geändert'}: " + ", ".join(p.name for p in neu))
    if args.check:
        return 1 if neu else 0
    for pfad, text in neu.items():
        pfad.write_bytes(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
