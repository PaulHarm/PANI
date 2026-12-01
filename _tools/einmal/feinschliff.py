#!/usr/bin/env python3
"""Einmal-Skript: Feinschliff nach der dritten Durchsicht (Dezember 2026).

DE und EN gleich:

  1. Brotkrumen: Alle Leistungsseiten zeigen drei Ebenen, zum Beispiel
     "Startseite / Leistungen / WEG-Verwaltung". Die Reporting-Seite bekommt
     "Startseite / Reporting" anstelle der Überzeile.
  2. Mieterportal: Das Etikett über der Überschrift entfällt, der Hinweis
     steht als erster Satz im Einleitungstext.
  3. Energetische Sanierung: Titelbereich mit Foto und Sprungmenü wie auf der
     Baubetreuungsseite.

Das Skript ist idempotent: Ein zweiter Lauf ändert nichts. Passt eine erwartete
Stelle nicht, bricht es mit Rückgabewert 2 ab, ohne zu schreiben.

Aufruf:
  python _tools/einmal/feinschliff.py --check   Probelauf, schreibt nichts
  python _tools/einmal/feinschliff.py           umstellen
"""
import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TRENNER = '<span aria-hidden="true">/</span>'

# Seite -> Name der dritten Ebene (wie im Menü).
KRUMEN = {
    "weg.html": "WEG-Verwaltung",
    "miethaus.html": "Miethausverwaltung",
    "sondereigentum.html": "Sondereigentum (SEV)",
    "zinshaus.html": "Zinshäuser &amp; Investoren",
    "nachfolge.html": "Nachfolge",
    "baubetreuung.html": "Baubetreuung",
    "en-weg.html": "WEG management",
    "en-miethaus.html": "Rental buildings",
    "en-sondereigentum.html": "Individual apartments (SEV)",
    "en-zinshaus.html": "Zinshaus &amp; investors",
    "en-succession.html": "Succession",
    "en-construction-support.html": "Construction support",
}
LEISTUNGEN = {"de": '<a href="leistungen.html">Leistungen</a>', "en": '<a href="en-services.html">Services</a>'}

SIZES = "(max-width: 800px) 100vw, max(48vw, min(90vh, 960px))"
FOTO_SEITE = "https://commons.wikimedia.org/wiki/File:Berlin_-_April_2018_(9860).jpg"
LIZENZ = "https://creativecommons.org/licenses/by-sa/4.0/"


def titelbereich(sprache, absatz, icon):
    """Titelbereich der Sanierungsseite. absatz ist der vorhandene Einleitungstext."""
    de = sprache == "de"
    alt = (
        "Berliner Wohnhaus mit Gerüst und Bauaufzug während einer Fassadensanierung, davor Bäume im Frühjahr"
        if de
        else "Berlin apartment building with scaffolding and a hoist during facade work, spring trees in front"
    )
    krumen = (
        f'<nav class="breadcrumbs" aria-label="Brotkrumennavigation">\n'
        f'            <a href="index.html">Startseite</a>{TRENNER}<a href="leistungen.html">Leistungen</a>{TRENNER}'
        f'<span aria-current="page">Energetische Sanierung</span>\n          </nav>'
        if de
        else f'<nav class="breadcrumbs" aria-label="Breadcrumb">\n'
        f'            <a href="en.html">Home</a>{TRENNER}<a href="en-services.html">Services</a>{TRENNER}'
        f'<span aria-current="page">Energy renovation</span>\n          </nav>'
    )
    titel = "Energetische Sanierung." if de else "Energy renovation."
    ziel = "anfrage.html?type=sanierung" if de else "en-enquiry.html?type=sanierung"
    knopf = "Betreuung anfragen" if de else "Request management"
    hinweis = "Baustellenansicht, kein Referenzobjekt" if de else "Construction site, not a managed property"
    sprung = (
        '<nav class="detail-nav" aria-label="Projektleistungen">\n        <div class="wrap">\n'
        '          <span aria-current="page" class="active">Energetische Sanierung</span><a href="baubetreuung.html">Baubetreuung</a>\n'
        "        </div>\n      </nav>"
        if de
        else '<nav class="detail-nav" aria-label="Project services">\n        <div class="wrap">\n'
        '          <span aria-current="page" class="active">Energy renovation</span><a href="en-construction-support.html">Construction support</a>\n'
        "        </div>\n      </nav>"
    )
    varianten = ",\n".join(f"              assets/sanierung-geruest-wohnhaus-{b}.webp {b}w" for b in (480, 800, 1280, 1920))
    return (
        f'<section class="hero detail-hero" id="top" aria-labelledby="page-title">\n'
        f'        <picture><source sizes="{SIZES}" srcset="\n{varianten}\n            " type="image/webp">\n'
        f'          <img fetchpriority="high" class="hero-photo" src="assets/sanierung-geruest-wohnhaus.jpg" alt="{alt}" '
        f'width="1280" height="960" decoding="async" style="object-position: center 40%"></picture>\n'
        f'        <div class="wrap hero-content">\n          {krumen}\n'
        f'          <h1 id="page-title">{titel}</h1>\n          {absatz}\n'
        f'          <div class="hero-actions">\n'
        f'            <a class="button button-light" href="{ziel}">{knopf}<svg class="icon" aria-hidden="true">\n'
        f"                {icon}</svg></a>\n          </div>\n        </div>\n"
        f'        <span class="hero-caption">{hinweis}</span>\n      </section>\n      {sprung}'
    )


def sanierung(name, text, fehler):
    sprache = "en" if name.startswith("en") else "de"
    if 'class="hero detail-hero"' in text:
        return text
    kopf = re.search(r'<header class="page-intro" id="top">.*?</header>', text, re.S)
    absatz = kopf and re.search(r"<p>.*?</p>", kopf.group(0), re.S)
    icon = re.search(r'<use href="assets/icons\.svg\?v=[0-9a-f]+#arrow-right" />', text)
    if not (kopf and absatz and icon and "<body>" in text):
        fehler.append(f"{name}: Kopf der Sanierungsseite nicht wie erwartet")
        return text
    text = text.replace(kopf.group(0), titelbereich(sprache, absatz.group(0), icon.group(0)))
    text = text.replace("<body>", '<body class="detail-page">', 1)
    # Bildnachweis in der Fußzeile, vor dem schließenden Block der unteren Zeile.
    wort = "Foto" if sprache == "de" else "Photo"
    zusatz = "bearbeitet" if sprache == "de" else "modified"
    nachweis = (
        f'<span class="footer-credit">{wort}:\n'
        f'            <a href="{FOTO_SEITE}" target="_blank" rel="noopener">Gregory Varnum</a>, '
        f'<a href="{LIZENZ}" target="_blank" rel="noopener">CC BY-SA 4.0</a>, {zusatz}</span>'
    )
    zeile = re.search(r"(<span>© PANI Hausverwaltung, Berlin</span>)(\s*)(</div>)", text)
    if not zeile:
        fehler.append(f"{name}: Fußzeile nicht wie erwartet")
        return text
    einzug = zeile.group(2)
    return text.replace(zeile.group(0), f"{zeile.group(1)}{einzug}  {nachweis}{einzug}{zeile.group(3)}", 1)


def bearbeite(name, text, fehler):
    sprache = "en" if name.startswith("en") else "de"
    nl = "\r\n" if "\r\n" in text else "\n"
    text = text.replace("\r\n", "\n")

    if name in KRUMEN:
        ende = f'{LEISTUNGEN[sprache]}{TRENNER}<span aria-current="page">{KRUMEN[name]}</span>'
        if ende not in text:
            alt = re.compile(re.escape(LEISTUNGEN[sprache]) + r"(\s*</nav>)")
            if not alt.search(text):
                fehler.append(f"{name}: Brotkrumen nicht wie erwartet")
            text = alt.sub(lambda m: ende + m.group(1), text, count=1)

    if name in ("reporting.html", "en-reporting.html") and 'class="breadcrumbs"' not in text:
        zeile = '<span class="eyebrow">Unsere Arbeitsweise</span>' if sprache == "de" else '<span class="eyebrow">How we work</span>'
        neu = (
            f'<nav class="breadcrumbs" aria-label="Brotkrumennavigation">\n'
            f'            <a href="index.html">Startseite</a>{TRENNER}<span aria-current="page">Reporting</span>\n          </nav>'
            if sprache == "de"
            else f'<nav class="breadcrumbs" aria-label="Breadcrumb">\n'
            f'            <a href="en.html">Home</a>{TRENNER}<span aria-current="page">Reporting</span>\n          </nav>'
        )
        if zeile not in text:
            fehler.append(f"{name}: Überzeile nicht gefunden")
        text = text.replace(zeile, neu, 1)

    if name in ("mieterportal.html", "en-portal.html") and 'class="portal-label"' in text:
        text = re.sub(r'\s*<span class="portal-label">[^<]*</span>', "", text, count=1)
        if sprache == "de":
            alt, neu = "<p>\n              Anliegen melden,", "<p>\n              Das Mieterportal ist in Vorbereitung. Anliegen melden,"
        else:
            alt, neu = "<p>\n              Report issues,", "<p>\n              The tenant portal is in preparation. Report issues,"
        if alt not in text:
            fehler.append(f"{name}: Einleitung nicht wie erwartet")
        text = text.replace(alt, neu, 1)

    if name in ("sanierung.html", "en-renovation.html"):
        text = sanierung(name, text, fehler)

    return text.replace("\n", nl)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="Probelauf, schreibt nichts")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    args = ap.parse_args()
    root = Path(args.root)
    fehler, neu = [], {}
    for pfad in sorted(root.glob("*.html")):
        alt = pfad.read_bytes().decode("utf-8")
        text = bearbeite(pfad.name, alt, fehler)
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
