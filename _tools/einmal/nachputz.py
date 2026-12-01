#!/usr/bin/env python3
"""Einmal-Skript: Nachputz nach der zweiten Durchsicht (Dezember 2026).

Nimmt wiederkehrende Muster aus den Seiten, DE und EN gleich:

  1. Schrittnummern 01, 02, ... fallen weg, außer auf wechsel.html,
     en-switch.html und im Fragebogen. Der Kasten bekommt die Klasse
     steps-plain (Linie oben statt Nummer). Auf der Leistungsübersicht fallen
     Kreise und Verbindungslinie weg (Klasse service-process-plain).
  2. Leistungsübersicht: die kleinen Zeilen über den Kartentiteln
     (catalog-kicker) fallen weg, die Überzeile über der Seitenüberschrift
     auch; "Drei Verwaltungsarten" rückt in die Überschrift.
  3. Kurzsätze aus zwei Wörtern sind zu ganzen Sätzen umformuliert.
  4. Der Mittelpunkt als Trenner ist durch Komma oder Doppelpunkt ersetzt
     (Fußzeile, Bildunterschriften, Musterreport). Seitentitel und die
     gezeichnete App-Oberfläche auf der Mieterportal-Seite bleiben.

Nicht angefasst: "500+" und "über 500 Einheiten" (Entscheidung offen).

Das Skript ist idempotent: Ein zweiter Lauf ändert nichts. Passt eine
erwartete Stelle nicht, bricht es mit Rückgabewert 2 ab, ohne zu schreiben.

Aufruf:
  python _tools/einmal/nachputz.py --check          Probelauf, schreibt nichts
  python _tools/einmal/nachputz.py                  umstellen
  python _tools/einmal/nachputz.py --root <ordner>  anderer Website-Ordner
"""
import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Seiten, auf denen die Schrittnummern bleiben.
NUMMERN_BLEIBEN = {"wechsel.html", "en-switch.html", "anfrage.html", "en-enquiry.html"}
UEBERSICHT = {"leistungen.html", "en-services.html"}

NUMMER = re.compile(r'\s*<div (?:aria-hidden="true" class="no"|class="no" aria-hidden="true")>\d\d</div>')
MARKER = re.compile(r'\s*<div class="service-process-marker">\s*<span class="no">\d\d</span>\s*</div>')
LINIE = re.compile(r'\s*<div class="process-journey-line" aria-hidden="true"></div>')
KICKER = re.compile(r'\s*<span class="catalog-kicker">[^<]*</span>')

# Wörtliche Ersetzungen je Datei: (alt, neu). Leerraum im Muster steht für
# beliebigen Leerraum, weil die Seiten umbrochen gesetzt sind.
TEXTE = {
    "leistungen.html": [
        ('<span class="eyebrow">Leistungen</span> <h1>', "<h1>"),
        ('<span class="eyebrow">Drei Verwaltungsarten</span> <h2 id="management-title">Verwaltung.</h2>',
         '<h2 id="management-title">Drei Verwaltungsarten.</h2>'),
        ("Fünf Wegmarken, ein ruhiger Übergang", "Vom ersten Gespräch bis zur laufenden Betreuung"),
        ("Erst verstehen. Dann entscheiden. Wir ordnen die Ausgangslage und stimmen die nächsten Schritte mit Ihnen ab.",
         "Wir verschaffen uns zuerst ein Bild von Ihrem Objekt und stimmen dann die nächsten Schritte mit Ihnen ab."),
    ],
    "en-services.html": [
        ('<span class="eyebrow">Services</span> <h1>', "<h1>"),
        ('<span class="eyebrow">Three kinds of management</span> <h2 id="management-title">Management.</h2>',
         '<h2 id="management-title">Three kinds of management.</h2>'),
        ("Five waypoints, one calm transition", "From the first conversation to day-to-day management"),
        ("Understand first. Decide next. We organise the starting point and agree the next steps with you.",
         "We first get a clear picture of your property, then agree the next steps with you."),
    ],
    "ueber-uns.html": [("Vier Menschen. Klare Verantwortung.", "Vier Menschen mit klarer Verantwortung.")],
    "en-about.html": [("Four people. Clear responsibilities.", "Four people with clear responsibilities.")],
    "reporting.html": [
        ("Ein Ansprechpartner. Alle Themen im Blick.", "Ein Ansprechpartner für alle Themen."),
        ("Ein Überblick. Keine losen Zahlen.", "Ein Überblick statt loser Zahlen."),
        ("Muster · keine Objektdaten", "Muster, keine Objektdaten"),
        ("Objektbetreuung · Themen im Überblick", "Objektbetreuung: Themen im Überblick"),
        ("Musterreport · ausschließlich Beispieldaten", "Musterreport, ausschließlich Beispieldaten"),
    ],
    "en-reporting.html": [
        ("One point of contact. A clear overview.", "One point of contact for every topic."),
        ("One overview. Not disconnected figures.", "One overview instead of disconnected figures."),
        ("Sample · illustrative only", "Sample, illustrative only"),
        ("Property management · At a glance", "Property management: at a glance"),
        ("Sample report · example data only", "Sample report, example data only"),
    ],
    "hausverwaltung-verkaufen.html": [("Selbst Verwalter. Kein anonymer Käufer.", "Selbst Verwalter, kein anonymer Käufer.")],
    "en-sell-your-company.html": [
        ("Property managers ourselves. Not an anonymous buyer.", "Property managers ourselves, not an anonymous buyer."),
    ],
    "mieterportal.html": [
        ("Konzeptillustration · keine aktive App · Beispieldaten", "Konzeptillustration mit Beispieldaten, keine aktive App"),
    ],
    "en-portal.html": [
        ("Concept illustration · not an active app · example data", "Concept illustration with example data, not an active app"),
    ],
}
# Auf allen Seiten.
UEBERALL = [
    ("© PANI Hausverwaltung · Berlin", "© PANI Hausverwaltung, Berlin"),
    ("Berliner Stadtansicht · kein Referenzobjekt", "Berliner Stadtansicht, kein Referenzobjekt"),
    ("Baustellenansicht · kein Referenzobjekt", "Baustellenansicht, kein Referenzobjekt"),
    ("Berlin city view · not a managed property", "Berlin city view, not a managed property"),
    ("Construction site · not a managed property", "Construction site, not a managed property"),
]


def muster(text):
    """Wörtlicher Text als Regex, in dem Leerraum beliebig lang sein darf."""
    return re.compile(r"\s+".join(re.escape(teil) for teil in text.split(" ")))


def bearbeite(name, text, fehler):
    if name not in NUMMERN_BLEIBEN and name not in UEBERSICHT and NUMMER.search(text):
        text = NUMMER.sub("", text)
        text, n = re.subn(r'<div class="steps">', '<div class="steps steps-plain">', text)
        if n != 1:
            fehler.append(f"{name}: {n} Schrittkästen statt einem")
    if name in UEBERSICHT:
        text = MARKER.sub("", text)
        text = LINIE.sub("", text)
        text = KICKER.sub("", text)
        text = text.replace('<ol class="service-process">', '<ol class="service-process service-process-plain">')
    for alt, neu in TEXTE.get(name, []) + UEBERALL:
        if muster(neu).search(text) and not muster(alt).search(text):
            continue  # schon umgestellt
        if name in TEXTE and (alt, neu) in TEXTE[name] and not muster(alt).search(text):
            fehler.append(f"{name}: Stelle nicht gefunden: {alt[:60]}")
            continue
        text = muster(alt).sub(lambda m: neu, text)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="Probelauf, schreibt nichts")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    args = ap.parse_args()
    root = Path(args.root)

    fehler, neu = [], {}
    for pfad in sorted(root.glob("*.html")):
        alt = pfad.read_bytes().decode("utf-8")  # Zeilenenden bleiben, wie sie sind
        text = bearbeite(pfad.name, alt, fehler)
        if text != alt:
            neu[pfad] = text
    if fehler:
        print("Nichts geschrieben:")
        for zeile in fehler:
            print("  " + zeile)
        return 2
    print(f"{len(neu)} Dateien {'wären zu ändern' if args.check else 'geändert'}.")
    if args.check:
        return 1 if neu else 0
    for pfad, text in neu.items():
        pfad.write_bytes(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
