#!/usr/bin/env python3
"""Setzt die gerenderten Häuser und Motive in den Fragebogen und in die Leistungsseiten ein.

Die Häuser kommen aus demselben Blender-Modell wie das Haus der Startseite (Ordner
Haus-3D neben dem Website-Ordner, Skript haus_realistisch.py). Die Formen stehen dort
in formen/<name>.json, der Aufruf formen_rendern.sh rendert sie nach web/:

  haus-aus-<name>.png        ohne Sonne unter bedecktem Himmel
  haus-miethaus-<name>.png   in der Sonne, Licht in allen Wohnungen
  haus-weg-<name>.png        in der Sonne, nur das Treppenhaus beleuchtet (nur "salbei")
  haus-eineaus-, haus-eine-  Licht nur in einer Wohnung, ohne und mit Sonne (nur "salbei")
  haus-platte-<name>.png     nur die Grundplatte, daraus wird der Schatten auf der Seite
  mass-<name>.json           Maßstab des Bildes
  umriss.json                Ecken der einen Wohnung (vom Haus der Startseite, gleiche Kamera)

Sechs Formen: einzel (das grüne PANI-Haus, Renderdateien "salbei"), mittel (Haus mit
Seitenflügel), gross (Vorder- und Hinterhaus), anlage (langer Block mit Hof), gruppe
(drei einzelne Häuser, Renderdateien "zinshaus"), geruest (das grüne Haus mit Baugerüst).

Daraus entstehen in assets/ je Form Bilder bau-<form>-<art>-<breite>.webp:

  ruhe      das Haus ohne Sonne, in Farbe, mit Schatten
  blass     dasselbe blass gemacht (nur einzel): "nicht gemeint" wie auf der Startseite
  licht     das Haus in der Sonne mit Licht in den Wohnungen, liegt über ruhe oder blass
  weg       das Haus in der Sonne, nur Treppenhaus beleuchtet (nur einzel)
  wohnung   die eine Wohnung aus dem Lichtbild (nur einzel)
  eineaus   ohne Sonne, Licht in einer Wohnung, mit Schatten (nur einzel)
  eine      in der Sonne, Licht in einer Wohnung, liegt über eineaus (nur einzel)

Die übrigen Karten des Fragebogens zeigen Figuren, Papiere, Schlüssel, Kalender und
Berlin-Karten aus requisiten.py im selben Ordner (requisiten_rendern.sh rendert sie nach
web/req-<name>-aus.png ohne Sonne und web/req-<name>-sonne.png in der Sonne). Aus Haus
und Requisiten entsteht je Karte ein Bildpaar karte-<wert>-ruhe und karte-<wert>-licht.

Karten brauchen 360 und 720 Pixel Breite; die Formen, die in der Slideshow der
Leistungsseite stehen, gibt es in ruhe und licht zusätzlich in 1100 Pixeln.

Eingesetzt wird:

  anfrage.html, en-enquiry.html     alle Karten der sechs Schritte mit Auswahl
  leistungen.html, en-services.html die drei Verwaltungsarten und die vier Szenen der Slideshow

Der frühere Baukasten der Zeichnungen (svg.enquiry-kit) entfällt aus dem Fragebogen.

Aufruf:
  python _tools/einmal/haeuser3d.py <ordner mit den Renderdateien>

Danach `python _tools/build.py`. Ein zweiter Lauf ändert nichts mehr.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import haus3d  # noqa: E402  blass(), schatten(), mit_maske(), ungerade()

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
KARTE, SZENE = (360, 720), (720, 1100)                 # Bildbreiten: Karten, Szenen der Slideshow
ALLE = (360, 720, 1100)
GEDAEMPFT = 0.6                                        # Karten: kleine Häuser nicht maßstäblich klein

# Form -> Zusatz der Renderdateien
FORMEN = {"einzel": "-salbei", "mittel": "-mittel", "gross": "-gross", "anlage": "-anlage", "gruppe": "-zinshaus",
          "geruest": "-geruest"}
PLATTE = {"geruest": "-salbei"}                        # gleiche Kamera, gleiche Platte wie das Haus ohne Gerüst
SZENEN_FORMEN = ("einzel", "mittel", "gross", "gruppe")   # nur diese brauchen die großen Bilder


# ---------------------------------------------------------------- Bilder
def speichern(bild, stamm, breiten):
    """Speichert das Bild in den Breiten; gibt [(Dateiname, Breite, Höhe)] zurück."""
    aus = []
    for nenn in breiten:
        b = min(nenn, bild.width)
        klein = bild.resize((b, round(b * bild.height / bild.width)), Image.LANCZOS)
        ziel = ASSETS / f"{stamm}-{nenn}.webp"
        klein.save(ziel, "WEBP", quality=80, method=6, alpha_quality=90)
        aus.append((ziel.name, klein.width, klein.height))
    kb = sum((ASSETS / d).stat().st_size for d, _, _ in aus) // 1024
    print(f"  {stamm}: {', '.join(f'{b}x{h}' for _, b, h in aus)}, zusammen {kb} KB")
    return aus


def form(quelle, name):
    """Alle Bilder einer Form. Gibt {"arten": {art: [(datei, breite, höhe)]}, "meter": Bildbreite in Metern,
    "roh": {art: Bild}} zurück; die Bilder unter "roh" dienen den zusammengesetzten Karten."""
    zusatz = FORMEN[name]
    breiten = ALLE if name in SZENEN_FORMEN else KARTE

    def lade(zustand):
        return Image.open(quelle / f"haus-{zustand}{zusatz}.png").convert("RGBA")

    aus = lade("aus")
    platte = Image.open(quelle / f"haus-platte{PLATTE.get(name, zusatz)}.png").convert("RGBA")
    lichter = {"licht": lade("miethaus")}
    if name == "einzel":
        lichter.update(weg=lade("weg"), eine=lade("eine"), eineaus=lade("eineaus"))
    k = aus.width / 1600
    deckung = np.maximum.reduce([np.asarray(b)[..., 3] for b in (aus, *lichter.values())])
    ys, xs = np.where(deckung > 8)
    rand, unten = round(14 * k), round(58 * k)             # unten Platz für den Schatten
    x0, x1 = max(xs.min() - rand, 0), min(xs.max() + 1 + rand, aus.width)
    y0, y1 = max(ys.min() - rand, 0), ys.max() + 1
    groesse = (x1 - x0, y1 - y0 + unten)

    def schnitt(bild):
        neu = Image.new("RGBA", groesse, (0, 0, 0, 0))
        neu.paste(bild.crop((x0, y0, x1, y1)), (0, 0))
        return neu

    schatten = haus3d.schatten(schnitt(platte), k)
    aus_s = schnitt(aus)
    roh = {"ruhe": Image.alpha_composite(schatten, aus_s)}
    arten = {"ruhe": speichern(roh["ruhe"], f"bau-{name}-ruhe", breiten)}
    for art, bild in lichter.items():
        roh[art] = schnitt(bild)
        if art == "eineaus":                           # liegt als Grundbild unter "eine", braucht also den Schatten
            roh[art] = Image.alpha_composite(schatten, roh[art])
        arten[art] = speichern(roh[art], f"bau-{name}-{art}", breiten if art == "licht" else KARTE)
    if name == "einzel":
        roh["blass"] = Image.alpha_composite(schatten, haus3d.blass(aus_s))
        arten["blass"] = speichern(roh["blass"], f"bau-{name}-blass", KARTE)
        umriss = json.loads((quelle / "umriss.json").read_text(encoding="utf-8"))
        punkte = [(x * aus.width - x0, y * aus.height - y0) for x, y in umriss["wohnung"]]
        feld = Image.new("L", groesse, 0)
        ImageDraw.Draw(feld).polygon(punkte, fill=255)
        feld = feld.filter(ImageFilter.MaxFilter(haus3d.ungerade(7 * k))).filter(ImageFilter.GaussianBlur(4 * k))
        arten["wohnung"] = speichern(haus3d.mit_maske(schnitt(lichter["licht"]), feld), f"bau-{name}-wohnung", KARTE)
    mass = json.loads((quelle / f"mass{zusatz}.json").read_text(encoding="utf-8"))["hoehe_je_meter"]
    return {"arten": arten, "meter": groesse[0] / (mass * aus.height), "roh": roh}


# ---------------------------------------------------------------- Karten aus Haus und Requisiten
LEINWAND = (1440, 960)                                 # Arbeitsfläche einer Karte, Seitenverhältnis der Karten
# Schatten der Requisiten. Unter bedecktem Himmel reicht er weit; damit er eng am Fuß bleibt, wird ein
# Grundwert abgezogen, der Rest zur Mitte hin gebündelt, verstärkt und gedeckelt.
SOCKEL, BUENDELN, STAERKE, HOECHST = 0.10, 1.25, 1.5, 0.45


def kasten(bild):
    """Rahmen des Gegenstands (ohne Schatten): x0, y0, x1, y1."""
    ys, xs = np.where(np.asarray(bild)[..., 3] > 40)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def weich(feld, radius):
    bild = Image.fromarray((feld * 255).clip(0, 255).astype(np.uint8))
    return np.asarray(bild.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32) / 255


def requisit(quelle, name):
    """Ein Requisit als (ruhe, licht, kasten). ruhe: ohne Sonne mit weichem Schatten in der Farbe der
    Seitenschatten; licht: in der Sonne und ohne Schatten, liegt auf der Seite über ruhe."""
    aus = np.asarray(Image.open(quelle / f"req-{name}-aus.png").convert("RGBA")).astype(np.float32) / 255
    sonne = Image.open(quelle / f"req-{name}-sonne.png").convert("RGBA")
    matte = np.asarray(sonne)[..., 3].astype(np.float32) / 255      # Deckung des Gegenstands, dort gibt es keinen Schatten
    alpha = aus[..., 3]
    farbe = np.clip(aus[..., :3] * (alpha / np.maximum(matte, 1e-3))[..., None], 0, 1)
    frei = (matte < 0.5).astype(np.float32)
    s = frei * (alpha - matte) / np.maximum(1 - matte, 1e-3)        # Schatten neben dem Gegenstand
    r = max(min(aus.shape[:2]) // 50, 3)
    s = np.where(frei > 0, s, weich(s, r) / np.maximum(weich(frei, r), 1e-3))   # darunter aus der Umgebung ergänzt
    s = np.clip(np.clip((s - SOCKEL) / (1 - SOCKEL), 0, 1) ** BUENDELN * STAERKE, 0, HOECHST)
    h, w = s.shape
    yy, xx = np.mgrid[0:h, 0:w]
    s *= np.clip(np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy]) / (0.07 * min(w, h)), 0, 1)   # läuft zum Rand hin aus
    unten = np.zeros((h, w, 4), np.float32)
    unten[..., :3] = np.array(haus3d.SCHATTENFARBE, np.float32) / 255
    unten[..., 3] = s
    oben = np.dstack([farbe, matte])
    ruhe = Image.alpha_composite(Image.fromarray((unten * 255).round().astype(np.uint8)),
                                 Image.fromarray((oben * 255).round().astype(np.uint8)))
    return ruhe, sonne, kasten(sonne)


def haus(bau, form_, grund, licht):
    """Ein Haus als (ruhe, licht, kasten) für die Arbeitsfläche."""
    roh = bau[form_]["roh"]
    return roh[grund], (roh[licht] if licht else None), kasten(roh[licht or grund])


class Flaeche:
    """Arbeitsfläche einer Karte: ein Bild ohne Sonne und eines in der Sonne, deckungsgleich."""

    def __init__(self):
        self.ruhe = Image.new("RGBA", LEINWAND, (0, 0, 0, 0))
        self.licht = Image.new("RGBA", LEINWAND, (0, 0, 0, 0))

    def setze(self, paar, breite=None, hoehe=None, x=None, mitte=None, unten=None, oben=None):
        """Setzt ein Paar so, dass der Gegenstand (ohne Schatten) die Breite oder Höhe hat und an der Stelle steht."""
        ruhe, licht, (x0, y0, x1, y1) = paar
        f = breite / (x1 - x0) if breite else hoehe / (y1 - y0)
        if mitte is not None:
            x = mitte - (x1 - x0) * f / 2
        if oben is not None:
            unten = oben + (y1 - y0) * f
        ort = (round(x - x0 * f), round(unten - y1 * f))
        for seite, bild in (("ruhe", ruhe), ("licht", licht)):
            if bild is not None:
                lage = Image.new("RGBA", LEINWAND, (0, 0, 0, 0))
                lage.paste(bild.resize((round(bild.width * f), round(bild.height * f)), Image.LANCZOS), ort)
                setattr(self, seite, Image.alpha_composite(getattr(self, seite), lage))
        return self

    def fertig(self, wert):
        deckung = np.maximum(np.asarray(self.ruhe)[..., 3], np.asarray(self.licht)[..., 3])
        ys, xs = np.where(deckung > 6)
        rahmen = (max(xs.min() - 8, 0), max(ys.min() - 8, 0), min(xs.max() + 9, LEINWAND[0]), min(ys.max() + 9, LEINWAND[1]))
        return {"ruhe": speichern(self.ruhe.crop(rahmen), f"karte-{wert}-ruhe", KARTE),
                "licht": speichern(self.licht.crop(rahmen), f"karte-{wert}-licht", KARTE)}


def szenen(quelle, bau):
    """Die zusammengesetzten Karten: {wert: {"ruhe": [...], "licht": [...]}}."""
    req = {}

    def r(name):
        if name not in req:
            req[name] = requisit(quelle, name)
        return req[name]

    eins = haus(bau, "einzel", "eineaus", "eine")       # Licht in einer Wohnung
    gruen = haus(bau, "einzel", "ruhe", "licht")
    blass = haus(bau, "einzel", "blass", None)
    aus = {}
    # Rolle
    aus["eigentuemer"] = Flaeche().setze(eins, breite=860, x=430, unten=860).setze(r("figur"), hoehe=540, x=205, unten=928).fertig("eigentuemer")
    aus["beirat"] = Flaeche().setze(r("beirat"), breite=1180, mitte=720, unten=880).fertig("beirat")
    aus["vertreter"] = Flaeche().setze(r("vertreter"), hoehe=780, mitte=720, unten=890).fertig("vertreter")
    aus["andere"] = Flaeche().setze(gruen, breite=660, x=720, unten=885).setze(r("sprecher"), hoehe=800, x=130, unten=925).fertig("andere")
    # Situation
    aus["wechsel"] = (Flaeche().setze(blass, breite=590, x=0, unten=850).setze(gruen, breite=680, x=740, unten=885)
                      .setze(r("pfeil"), breite=215, x=585, oben=455).fertig("wechsel"))
    aus["selbst"] = Flaeche().setze(gruen, breite=860, x=20, unten=850).setze(r("buch"), breite=600, x=820, unten=925).fertig("selbst")
    aus["neu"] = Flaeche().setze(gruen, breite=860, x=20, unten=850).setze(r("schluessel"), hoehe=560, x=910, unten=925).fertig("neu")
    aus["gekuendigt"] = Flaeche().setze(gruen, breite=860, x=20, unten=850).setze(r("kalender"), hoehe=520, x=900, unten=925).fertig("gekuendigt")
    aus["sonstiges"] = Flaeche().setze(gruen, breite=860, x=20, unten=880).setze(r("blase"), breite=500, x=900, oben=110).fertig("sonstiges")
    # Themen
    aus["abrechnung"] = Flaeche().setze(r("stapel"), hoehe=790, mitte=720, unten=895).fertig("abrechnung")
    aus["reporting"] = Flaeche().setze(r("bericht"), hoehe=790, mitte=720, unten=895).fertig("reporting")
    # Lage
    for wert, name in (("berlin-ring", "karte-ring"), ("berlin-aussen", "karte-aussen"), ("mehrere", "karte-mehrere"),
                       ("ausserhalb", "karte-umland")):
        aus[wert] = Flaeche().setze(r(name), breite=1300, mitte=720, unten=880).fertig(wert)
    return aus


def img(bau, name, art, klasse, sizes, breiten=KARTE):
    dateien = [d for d in bau[name]["arten"][art] if d[0].rsplit("-", 1)[1] in {f"{b}.webp" for b in breiten}]
    _, b, h = dateien[-1]
    srcset = ", ".join(f"assets/{d} {w}w" for d, w, _ in dateien)
    return (f'<img class="{klasse}" src="assets/{dateien[0][0]}" srcset="{srcset}" sizes="{sizes}" '
            f'width="{b}" height="{h}" alt="" loading="lazy" decoding="async" />')


# ---------------------------------------------------------------- Fragebogen
# Karte -> (Form, Grundbild, Lichtbild oder None, Art) oder "szene" für ein zusammengesetztes Bild. Arten:
#   wahl   Licht und Sonne erst bei der Auswahl
#   teil   das Lichtbild zeigt, was verwaltet wird, und ist immer zu sehen
#   offen  blasses Haus mit Fragezeichen
MASSSTAB = ("objekt", "groesse")                       # hier stehen die Häuser im gedämpften Maßstab zueinander
KARTEN = {
    "objekt": {
        "weg": ("einzel", "blass", "weg", "teil"),
        "miethaus": ("einzel", "blass", "licht", "teil"),
        "wohnung": ("einzel", "blass", "wohnung", "teil"),
        "zinshaus": ("gruppe", "ruhe", "licht", "wahl"),
        "offen": ("einzel", "blass", None, "offen"),
    },
    "groesse": {
        "bis-10": ("einzel", "ruhe", "licht", "wahl"),
        "11-30": ("mittel", "ruhe", "licht", "wahl"),
        "31-80": ("gross", "ruhe", "licht", "wahl"),
        "ueber-80": ("anlage", "ruhe", "licht", "wahl"),
        "unbekannt": ("einzel", "blass", None, "offen"),
    },
    "rolle": {"eigentuemer": "szene", "beirat": "szene", "vertreter": "szene", "andere": "szene"},
    "situation": {"wechsel": "szene", "selbst": "szene", "neu": "szene", "gekuendigt": "szene", "sonstiges": "szene"},
    "themen": {
        "sanierung": ("geruest", "ruhe", "licht", "wahl"),
        "abrechnung": "szene",
        "vermietung": ("einzel", "eineaus", "eine", "wahl"),
        "reporting": "szene",
        "keine": ("einzel", "ruhe", "licht", "wahl"),
    },
    "lage": {"berlin-ring": "szene", "berlin-aussen": "szene", "mehrere": "szene", "ausserhalb": "szene"},
}
KARTEN_SIZES = "(max-width: 600px) 110px, 280px"
KARTE_ALT = re.compile(r'<svg class="choice-art".*?</svg>|<span class="choice-art choice-house.*?</span>', re.S)


def img_dateien(dateien, klasse, sizes):
    _, b, h = dateien[-1]
    srcset = ", ".join(f"assets/{d} {w}w" for d, w, _ in dateien)
    return (f'<img class="{klasse}" src="assets/{dateien[0][0]}" srcset="{srcset}" sizes="{sizes}" '
            f'width="{b}" height="{h}" alt="" loading="lazy" decoding="async" />')


def breite_frei(dateien):
    """Breite eines Bildes in der Karte, sodass es etwa vier Fünftel der Höhe füllt (Karte 3 zu 2)."""
    _, b, h = dateien[-1]
    return round(min(90.0, 80 * (b / h) / 1.5), 1)                     # höchstens neun Zehntel der Breite


def karte(bau, schritt, wert):
    eintrag = KARTEN[schritt][wert]
    if eintrag == "szene":
        paar = bau["szenen"][wert]
        teile = [img_dateien(paar["ruhe"], "house-base", KARTEN_SIZES), img_dateien(paar["licht"], "house-lit", KARTEN_SIZES)]
        return (f'<span class="choice-art choice-house" style="--b:{breite_frei(paar["ruhe"])}%" aria-hidden="true">'
                f'{"".join(teile)}</span>')
    name, grund, licht, art = eintrag
    if schritt in MASSSTAB:
        formen = {k[0] for k in KARTEN[schritt].values()}
        groesste = max(bau[f]["meter"] for f in formen)
        breite = round(98 * (bau[name]["meter"] / groesste) ** GEDAEMPFT, 1)
    else:
        breite = breite_frei(bau[name]["arten"][grund])
    teile = [img(bau, name, grund, "house-base", KARTEN_SIZES)]
    if licht:
        teile.append(img(bau, name, licht, "house-lit", KARTEN_SIZES))
    klasse = {"wahl": "", "teil": " is-part", "offen": " is-open"}[art]
    return f'<span class="choice-art choice-house{klasse}" style="--b:{breite}%" aria-hidden="true">{"".join(teile)}</span>'


BAUKASTEN = re.compile(r'[ \t]*<svg class="enquiry-kit".*?</svg>\n', re.S)


def fragebogen(html, bau, datei):
    html = BAUKASTEN.sub("", html)                         # Baukasten der früheren Zeichnungen
    for schritt, karten in KARTEN.items():
        for wert in karten:
            kopf = r'(<input[^>]*name="%s"[^>]*value="%s"[^>]*>\s*)' % (re.escape(schritt), re.escape(wert))
            html, n = re.subn(kopf + "(?:" + KARTE_ALT.pattern + ")", lambda m: m.group(1) + karte(bau, schritt, wert),
                              html, count=1, flags=re.S)
            assert n == 1, (datei, schritt, wert)
    return html


# ---------------------------------------------------------------- Leistungsseite
TYPEN = ("weg", "licht", "wohnung")                     # WEG, Miethaus, Sondereigentum
TYP_SIZES = "(max-width: 700px) 90px, 170px"
TYP_ALT = re.compile(r'(<div class="type-art">)\s*(?:<svg.*?</svg>|<span class="type-house".*?</span>)\s*(</div>)', re.S)

# Szene -> (Form, x, y, Breite des Hauses in Einheiten der Zeichenfläche 760 x 590, Einzelheiten als SVG)
SZENEN = {
    "investors": ("mittel", 4, 142, 548, """
<g class="scene-detail scene-card">
  <path d="M462 176H690V484H462Z" fill="#fff" stroke="#a9b8aa" stroke-width="1.5" />
  <path d="M486 206H565M486 221H535" fill="none" stroke="#718879" stroke-width="3" stroke-linecap="round" />
  <path d="M486 268H666M486 306H666M486 344H666" fill="none" stroke="#e1e7df" stroke-width="1.5" />
  <g fill="#b9ccb8">
    <path class="scene-bar scene-bar-1" d="M496 310H526V382H496Z" />
    <path class="scene-bar scene-bar-2" d="M548 279H578V382H548Z" />
    <path class="scene-bar scene-bar-3" d="M600 292H630V382H600Z" />
  </g>
  <path class="scene-stroke" pathLength="1" d="M492 304L537 275L583 287L644 253" fill="none" stroke="#a66d50" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" />
  <path d="M486 382H666M486 413H666M486 437H555M590 437H651" fill="none" stroke="#94a697" stroke-width="2" />
</g>"""),
    "portfolio": ("gruppe", 6, 78, 700, """
<g class="scene-detail scene-card">
  <path d="M490 340H732V530H490Z" fill="#fff" stroke="#a9b8aa" stroke-width="1.5" />
  <path d="M514 370H588" fill="none" stroke="#718879" stroke-width="3" stroke-linecap="round" />
  <path d="M514 399H708" fill="none" stroke="#e1e7df" stroke-width="1.5" />
  <circle cx="522" cy="427" r="8" fill="#e6cc8a" stroke="#c0a257" stroke-width="1.5" />
  <circle cx="522" cy="463" r="8" fill="#b1caa0" stroke="#84a271" stroke-width="1.5" />
  <circle cx="522" cy="499" r="8" fill="#abc0cf" stroke="#7f99ad" stroke-width="1.5" />
  <path d="M544 427H628M544 463H612M544 499H636" fill="none" stroke="#94a697" stroke-width="2.5" stroke-linecap="round" />
  <path class="scene-stroke" pathLength="1" d="M680 427L688 435L703 418" fill="none" stroke="#6d8c71" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
  <path class="scene-stroke" pathLength="1" d="M680 463L688 471L703 454" fill="none" stroke="#6d8c71" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
  <path class="scene-stroke" pathLength="1" d="M680 499L688 507L703 490" fill="none" stroke="#6d8c71" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
</g>"""),
    "rental": ("gross", 40, 106, 600, """
<g class="scene-detail">
  <path d="M618 108H727M673 53V163" fill="none" stroke="#b7c5b6" stroke-width="1.5" />
  <circle cx="673" cy="108" r="31" fill="#f6f8f3" stroke="#6d8c71" stroke-width="2" />
  <path class="scene-stroke" pathLength="1" d="M659 108L669 118L687 97" fill="none" stroke="#6d8c71" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
</g>"""),
    "handover": ("einzel", 22, 96, 452, """
<g class="scene-detail scene-card">
  <path d="M468 291H536L551 310H696V470H468Z" fill="#becfbc" stroke="#6d8771" stroke-width="2" stroke-linejoin="round" />
  <g class="scene-paper">
    <path d="M492 251H641L672 282V424H492Z" fill="#fff" stroke="#6d8771" stroke-width="2" stroke-linejoin="round" />
    <path d="M641 251V282H672M516 286H578M516 314H647M516 337H617" fill="none" stroke="#94a697" stroke-width="2.5" stroke-linecap="round" />
    <path class="scene-stroke" pathLength="1" d="M517 366L527 376L545 357" fill="none" stroke="#a66d50" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
  </g>
  <path d="M450 386H550L566 367H711L696 470H468Z" fill="#e1e8db" stroke="#6d8771" stroke-width="2" stroke-linejoin="round" />
  <path d="M555 415H616M555 431H594" stroke="#819980" stroke-width="2.5" stroke-linecap="round" />
</g>"""),
}
SZENE_SIZES = "(max-width: 700px) 80vw, 460px"
SZENE_ALT = re.compile(
    r'(<article class="special-slide[^"]*"[^>]*>\s*<div class="catalog-art">)(.*?)(</div>\s*<div class="catalog-item-copy">)', re.S)


def einruecken(text, tiefe):
    return "\n".join((" " * tiefe + z) if z.strip() else z for z in text.strip("\n").split("\n"))


def typ(bau, art):
    _, b, h = bau["einzel"]["arten"]["blass"][-1]
    return (f'<span class="type-house" style="aspect-ratio: {b} / {h}" aria-hidden="true">'
            f'{img(bau, "einzel", "blass", "house-base", TYP_SIZES)}{img(bau, "einzel", art, "house-part", TYP_SIZES)}</span>')


def szene(bau, schluessel, tiefe):
    name, x, y, w, einzelheiten = SZENEN[schluessel]
    lage = f' style="--x:{x};--y:{y};--w:{w}" alt=""'
    haus = img(bau, name, "ruhe", "scene-house", SZENE_SIZES, SZENE).replace(' alt=""', lage)
    licht = img(bau, name, "licht", "scene-house scene-lit", SZENE_SIZES, SZENE).replace(' alt=""', lage)
    block = "\n".join([
        f'<div class="scene scene-{schluessel}" aria-hidden="true">',
        f'  {haus}',
        f'  {licht}',
        '  <svg class="service-scene" viewBox="0 0 760 590" focusable="false">',
        einruecken(einzelheiten, 4),
        '  </svg>',
        '</div>',
    ])
    return "\n" + einruecken(block, tiefe) + "\n" + " " * (tiefe - 2)


def leistungen(html, bau, datei):
    arten = iter(TYPEN)
    html, n = TYP_ALT.subn(lambda m: f'{m.group(1)}\n                {typ(bau, next(arten))}\n              {m.group(2)}', html)
    assert n == 3, (datei, "Verwaltungsarten", n)
    folgen = iter(SZENEN)
    html, n = SZENE_ALT.subn(lambda m: m.group(1) + szene(bau, next(folgen), 18) + m.group(3), html)
    assert n == 4, (datei, "Szenen", n)
    return html


# ---------------------------------------------------------------- Ablauf
def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    quelle = Path(sys.argv[1])
    print("Bilder:")
    bau = {name: form(quelle, name) for name in FORMEN}
    for name, b in bau.items():
        print(f"  {name}: {b['meter']:.1f} m breit")
    bau["szenen"] = szenen(quelle, bau)
    print("Seiten:")
    for datei, einsetzen in (("anfrage.html", fragebogen), ("en-enquiry.html", fragebogen),
                             ("leistungen.html", leistungen), ("en-services.html", leistungen)):
        pfad = ROOT / datei
        alt = pfad.read_bytes().decode("utf-8")
        zeilenende = "\r\n" if "\r\n" in alt else "\n"     # die Seiten behalten ihre Zeilenenden
        neu = einsetzen(alt.replace("\r\n", "\n"), bau, datei).replace("\n", zeilenende)
        if neu != alt:
            pfad.write_bytes(neu.encode("utf-8"))
        print(f"  {datei}: {'geändert' if neu != alt else 'unverändert'}")


if __name__ == "__main__":
    main()
