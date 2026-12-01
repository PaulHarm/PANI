#!/usr/bin/env python3
"""Einmal-Skript: stellt die Fotos auf große Varianten und drei neue Motive um.

Stand Dezember 2026. Die Bilddateien selbst erzeugt `_tools/varianten.py` aus
den Originalen von Wikimedia Commons. Dieses Skript schreibt die Bildblöcke
(<picture>) der Seiten neu und zieht Quellenangaben und Vorschaubilder nach:

  WEG, Zinshaus, Nachfolge, Miethaus   gleiches Motiv, Varianten bis 1920 px
  Sondereigentum                       neues Motiv: Fenster mit Balkongitter
  Baubetreuung                         neues Motiv: eingerüsteter Altbau
  Sanierung (Leistungsübersicht)       neues Motiv: Wohnhaus mit Gerüst

Das Skript ist idempotent: Ein zweiter Lauf ändert nichts. Passt eine erwartete
Stelle nicht, bricht es mit Rückgabewert 2 ab, ohne zu schreiben.

Aufruf:
  python _tools/einmal/titelbilder.py --check   Probelauf, schreibt nichts
  python _tools/einmal/titelbilder.py           umstellen
"""
import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HOCH = "(max-width: 800px) max(100vw, 500px), 48vw"
QUER = "(max-width: 800px) 100vw, max(48vw, min(90vh, 960px))"
KARTE = "(max-width: 800px) 100vw, (max-width: 1336px) 50vw, 601px"
KARTE_BREIT = "(max-width: 800px) 115vw, (max-width: 1336px) 58vw, 700px"

C = "https://commons.wikimedia.org/wiki/File:"
SEV_SEITE = C + "Berlin-Charlottenburg_Goethestra%C3%9Fe_81_Fenster_489.jpg"
BAU_SEITE = C + "Happygolucky_Hotel_%2B_Hostel_am_Stuttgarter_Platz_17_Berlin-Charlottenburg_02.jpg"
SAN_SEITE = C + "Berlin_-_April_2018_(9860).jpg"

# alter Stamm -> (neuer Stamm, Breiten, Maße des Rückfall-JPEG, Alt-Texte oder None)
BILDER = {
    "weg-hauseingang-portal": ("weg-hauseingang-portal", (480, 800, 1280, 1920), (1280, 1920), None),
    "zinshaus-gruenderzeit-fassade": ("zinshaus-gruenderzeit-fassade", (480, 800, 1280, 1742), (1280, 2200), None),
    "nachfolge-altbau-treppenhaus": ("nachfolge-altbau-treppenhaus", (480, 800, 1280, 1920), (1280, 1707), None),
    "miethaus-hinterhof-kopenhagener": ("miethaus-hinterhof-kopenhagener", (480, 800, 1280, 1920), (1280, 854), None),
    "sondereigentum-fluegeltuer-altbau": (
        "sondereigentum-fenster-balkon", (480, 800, 1280, 1920, 2560), (1280, 853),
        {"de": "Fenster mit bepflanztem, schmiedeeisernem Balkongitter an einem Altbau in Berlin-Charlottenburg",
         "en": "Window with a planted wrought-iron balcony railing on a period building in Berlin-Charlottenburg"},
    ),
    "baubetreuung-baustelle": (
        "baubetreuung-geruest-altbau", (480, 800, 1280, 1920, 2560), (1280, 830),
        {"de": "Eingerüstete Fassade eines Altbaus neben sanierten Gründerzeithäusern in Berlin-Charlottenburg",
         "en": "Scaffolded facade of a period building next to restored houses in Berlin-Charlottenburg"},
    ),
    "sanierung-baustelle": (
        "sanierung-geruest-wohnhaus", (480, 800, 1280), (1280, 960),
        {"de": "Berliner Wohnhaus mit Gerüst und Bauaufzug während einer Fassadensanierung, davor Bäume im Frühjahr",
         "en": "Berlin apartment building with scaffolding and a hoist during facade work, spring trees in front"},
    ),
}
# Bildausschnitt im Titelbereich (object-position), nur wo er sich ändert.
POSITION = {"sondereigentum-fenster-balkon": "85% center", "baubetreuung-geruest-altbau": "65% center"}
QUERFORMAT = {"miethaus-hinterhof-kopenhagener", "sondereigentum-fenster-balkon", "baubetreuung-geruest-altbau"}

# Wörtliche Ersetzungen je Datei (Quellenangaben, Vorschaubilder).
TEXTE = {
    "sondereigentum.html": [
        ("assets/social/sondereigentum-fluegeltuer-altbau.jpg", "assets/social/sondereigentum-fenster-balkon.jpg"),
        ('<meta content="Zweiflügelige Jugendstil-Wohnungstür mit geschnitzten Ornamenten und ovalen Fenstern in einem Berliner Altbau" property="og:image:alt">',
         '<meta content="Fenster mit bepflanztem, schmiedeeisernem Balkongitter an einem Altbau in Berlin-Charlottenburg" property="og:image:alt">'),
        ('<a href="https://commons.wikimedia.org/wiki/File:T%C3%BCr_berliner_altbau_2018-04-23_-_1.jpg" target="_blank" rel="noopener">Z thomas, CC BY-SA 3.0</a>',
         f'<a href="{SEV_SEITE}" target="_blank" rel="noopener">GFreihalter</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>, bearbeitet'),
    ],
    "en-sondereigentum.html": [
        ("assets/social/sondereigentum-fluegeltuer-altbau.jpg", "assets/social/sondereigentum-fenster-balkon.jpg"),
        ('<meta content="Art Nouveau double apartment door with carved ornaments and oval windows in a Berlin period building" property="og:image:alt">',
         '<meta content="Window with a planted wrought-iron balcony railing on a period building in Berlin-Charlottenburg" property="og:image:alt">'),
        ('<a href="https://commons.wikimedia.org/wiki/File:T%C3%BCr_berliner_altbau_2018-04-23_-_1.jpg" target="_blank" rel="noopener">Z thomas, CC BY-SA 3.0</a>',
         f'<a href="{SEV_SEITE}" target="_blank" rel="noopener">GFreihalter</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>, modified'),
    ],
    "baubetreuung.html": [
        ("assets/social/baubetreuung-geruest.jpg", "assets/social/baubetreuung-geruest-altbau.jpg"),
        ('<meta content="Handwerker auf einem Gerüst an einem älteren Backsteingebäude" property="og:image:alt">',
         '<meta content="Eingerüstete Fassade eines Altbaus in Berlin-Charlottenburg" property="og:image:alt">'),
        ('<a href="https://commons.wikimedia.org/wiki/File:Brickwork_renovation_-_DPLA_-_9e450b5aad67bc2b358d0b20ea59f8fc.jpg" target="_blank" rel="noopener">David E. Lucas, Columbus Metropolitan Library / DPLA, Public Domain</a>',
         f'<a href="{BAU_SEITE}" target="_blank" rel="noopener">Singlespeedfahrer, CC0 (Ausschnitt)</a>'),
    ],
    "en-construction-support.html": [
        ("assets/social/baubetreuung-geruest.jpg", "assets/social/baubetreuung-geruest-altbau.jpg"),
        ('<meta content="Worker on scaffolding at an older brick building" property="og:image:alt">',
         '<meta content="Scaffolded facade of a period building in Berlin-Charlottenburg" property="og:image:alt">'),
        ('<a href="https://commons.wikimedia.org/wiki/File:Brickwork_renovation_-_DPLA_-_9e450b5aad67bc2b358d0b20ea59f8fc.jpg" target="_blank" rel="noopener">David E. Lucas, Columbus Metropolitan Library / DPLA, Public Domain</a>',
         f'<a href="{BAU_SEITE}" target="_blank" rel="noopener">Singlespeedfahrer, CC0 (cropped)</a>'),
    ],
    "leistungen.html": [
        ('<a href="https://commons.wikimedia.org/wiki/File:BuildingSite.jpg" target="_blank" rel="noopener">Andrew Dunn</a>, <a href="https://creativecommons.org/licenses/by-sa/2.0/" target="_blank" rel="noopener">CC BY-SA 2.0</a><br>',
         f'<a href="{SAN_SEITE}" target="_blank" rel="noopener">Gregory Varnum</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>, bearbeitet<br>'),
        ('<a href="https://commons.wikimedia.org/wiki/File:Brickwork_renovation_-_DPLA_-_9e450b5aad67bc2b358d0b20ea59f8fc.jpg" target="_blank" rel="noopener">David E. Lucas, Columbus Metropolitan Library / DPLA, Public Domain</a>',
         f'<a href="{BAU_SEITE}" target="_blank" rel="noopener">Singlespeedfahrer, CC0 (Ausschnitt)</a>'),
    ],
    "en-services.html": [
        ('<a href="https://commons.wikimedia.org/wiki/File:BuildingSite.jpg" target="_blank" rel="noopener">Andrew Dunn</a>, <a href="https://creativecommons.org/licenses/by-sa/2.0/" target="_blank" rel="noopener">CC BY-SA 2.0</a><br>',
         f'<a href="{SAN_SEITE}" target="_blank" rel="noopener">Gregory Varnum</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>, modified<br>'),
        ('<a href="https://commons.wikimedia.org/wiki/File:Brickwork_renovation_-_DPLA_-_9e450b5aad67bc2b358d0b20ea59f8fc.jpg" target="_blank" rel="noopener">David E. Lucas, Columbus Metropolitan Library / DPLA, Public Domain</a>',
         f'<a href="{BAU_SEITE}" target="_blank" rel="noopener">Singlespeedfahrer, CC0 (cropped)</a>'),
    ],
}

PICTURE = re.compile(r"<picture>.*?</picture>", re.S)


def muster(text):
    return re.compile(r"\s+".join(re.escape(teil) for teil in text.split(" ")))


def block(alt_block, sprache, zeilenende):
    """Baut einen <picture>-Block neu. Gibt None zurück, wenn er kein Foto der Tabelle zeigt."""
    treffer = re.search(r'src="assets/([a-z0-9-]+)\.jpg"', alt_block)
    if not treffer:
        return None
    stamm_alt = treffer.group(1)
    if stamm_alt in BILDER:
        stamm, breiten, masse, alts = BILDER[stamm_alt]
    else:
        neu = {wert[0]: wert for wert in BILDER.values()}
        if stamm_alt not in neu:
            return None
        stamm, breiten, masse, alts = neu[stamm_alt]
    img = re.search(r"<img\b[^>]*>", alt_block).group(0)
    titelbild = 'class="hero-photo"' in img
    if titelbild:
        sizes = QUER if stamm in QUERFORMAT else HOCH
    else:
        sizes = KARTE_BREIT if stamm in QUERFORMAT else KARTE
    alt = alts[sprache] if alts else re.search(r'alt="([^"]*)"', img).group(1)
    einzug = re.search(r"\n([ \t]*)assets/", alt_block)
    einzug = einzug.group(1) if einzug else "              "
    zeilen = (",\n").join(f"{einzug}assets/{stamm}-{b}.webp {b}w" for b in breiten)
    position = POSITION.get(stamm)
    if position is None:
        alte_position = re.search(r'style="object-position: ([^"]*)"', img)
        position = alte_position.group(1) if alte_position and stamm_alt == stamm else None
    stil = f' style="object-position: {position}"' if titelbild and position else ""
    lade = 'fetchpriority="high" class="hero-photo" ' if titelbild else ""
    faul = "" if titelbild else ' loading="lazy"'
    einzug_img = re.search(r"\n([ \t]*)<img", alt_block).group(1)
    einzug_ende = einzug[:-2] if len(einzug) >= 2 else einzug
    neu_block = (
        f'<picture><source sizes="{sizes}" srcset="\n{zeilen}\n{einzug_ende}" type="image/webp">\n'
        f'{einzug_img}<img {lade}src="assets/{stamm}.jpg" alt="{alt}" width="{masse[0]}" height="{masse[1]}"'
        f'{faul} decoding="async"{stil}></picture>'
    )
    return neu_block.replace("\n", zeilenende)


def bearbeite(name, text, fehler):
    sprache = "en" if name.startswith("en") else "de"
    zeilenende = "\r\n" if "\r\n" in text else "\n"

    def ersetze(m):
        neu = block(m.group(0).replace("\r\n", "\n"), sprache, zeilenende)
        return m.group(0) if neu is None else neu

    text = PICTURE.sub(ersetze, text)
    for alt, neu in TEXTE.get(name, []):
        if muster(neu).search(text) and not muster(alt).search(text):
            continue
        if not muster(alt).search(text):
            fehler.append(f"{name}: Stelle nicht gefunden: {alt[:70]}")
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
