#!/usr/bin/env python3
"""Setzt die gerenderten, farbigen Häuser in den Fragebogen und in die Leistungsseiten ein.

Die Häuser kommen aus demselben Blender-Modell wie das Haus der Startseite (Ordner
Haus-3D neben dem Website-Ordner, Skript haus_realistisch.py). Die Formen stehen dort
in formen/<name>.json, der Aufruf formen_rendern.sh rendert sie nach web/:

  haus-aus-<name>.png        ohne Sonne unter bedecktem Himmel
  haus-miethaus-<name>.png   in der Sonne, Licht in allen Wohnungen
  haus-weg-<name>.png        in der Sonne, nur das Treppenhaus beleuchtet (nur "salbei")
  haus-platte-<name>.png     nur die Grundplatte, daraus wird der Schatten auf der Seite
  mass-<name>.json           Maßstab des Bildes
  umriss.json                Ecken der einen Wohnung (vom Haus der Startseite, gleiche Kamera)

Fünf Formen: einzel (das grüne PANI-Haus, Renderdateien "salbei"), mittel (Haus mit
Seitenflügel), gross (Vorder- und Hinterhaus), anlage (langer Block mit Hof), gruppe
(drei einzelne Häuser, Renderdateien "zinshaus").

Daraus entstehen in assets/ je Form Bilder bau-<form>-<art>-<breite>.webp:

  ruhe      das Haus ohne Sonne, in Farbe, mit Schatten
  blass     dasselbe blass gemacht (nur einzel): "nicht gemeint" wie auf der Startseite
  licht     das Haus in der Sonne mit Licht in den Wohnungen, liegt über ruhe oder blass
  weg       das Haus in der Sonne, nur Treppenhaus beleuchtet (nur einzel)
  wohnung   die eine Wohnung aus dem Lichtbild (nur einzel)

Karten brauchen 360 und 720 Pixel Breite; die Formen, die in der Slideshow der
Leistungsseite stehen, gibt es in ruhe und licht zusätzlich in 1100 Pixeln.

Eingesetzt wird:

  anfrage.html, en-enquiry.html     Karten der Schritte "objekt" und "groesse"
  leistungen.html, en-services.html die drei Verwaltungsarten und die vier Szenen der Slideshow

Die übrigen Schritte des Fragebogens behalten ihre Zeichnungen aus _illus/.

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
FORMEN = {"einzel": "-salbei", "mittel": "-mittel", "gross": "-gross", "anlage": "-anlage", "gruppe": "-zinshaus"}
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
    """Alle Bilder einer Form. Gibt {"arten": {art: [(datei, breite, höhe)]}, "meter": Bildbreite in Metern} zurück."""
    zusatz = FORMEN[name]
    breiten = ALLE if name in SZENEN_FORMEN else KARTE

    def lade(zustand):
        return Image.open(quelle / f"haus-{zustand}{zusatz}.png").convert("RGBA")

    aus, platte = lade("aus"), lade("platte")
    lichter = {"licht": lade("miethaus")}
    if name == "einzel":
        lichter["weg"] = lade("weg")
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
    arten = {"ruhe": speichern(Image.alpha_composite(schatten, aus_s), f"bau-{name}-ruhe", breiten)}
    for art, bild in lichter.items():
        arten[art] = speichern(schnitt(bild), f"bau-{name}-{art}", breiten if art == "licht" else KARTE)
    if name == "einzel":
        arten["blass"] = speichern(Image.alpha_composite(schatten, haus3d.blass(aus_s)), f"bau-{name}-blass", KARTE)
        umriss = json.loads((quelle / "umriss.json").read_text(encoding="utf-8"))
        punkte = [(x * aus.width - x0, y * aus.height - y0) for x, y in umriss["wohnung"]]
        feld = Image.new("L", groesse, 0)
        ImageDraw.Draw(feld).polygon(punkte, fill=255)
        feld = feld.filter(ImageFilter.MaxFilter(haus3d.ungerade(7 * k))).filter(ImageFilter.GaussianBlur(4 * k))
        arten["wohnung"] = speichern(haus3d.mit_maske(schnitt(lichter["licht"]), feld), f"bau-{name}-wohnung", KARTE)
    mass = json.loads((quelle / f"mass{zusatz}.json").read_text(encoding="utf-8"))["hoehe_je_meter"]
    return {"arten": arten, "meter": groesse[0] / (mass * aus.height)}


def img(bau, name, art, klasse, sizes, breiten=KARTE):
    dateien = [d for d in bau[name]["arten"][art] if d[0].rsplit("-", 1)[1] in {f"{b}.webp" for b in breiten}]
    _, b, h = dateien[-1]
    srcset = ", ".join(f"assets/{d} {w}w" for d, w, _ in dateien)
    return (f'<img class="{klasse}" src="assets/{dateien[0][0]}" srcset="{srcset}" sizes="{sizes}" '
            f'width="{b}" height="{h}" alt="" loading="lazy" decoding="async" />')


# ---------------------------------------------------------------- Fragebogen
# Karte -> (Form, Grundbild, Lichtbild oder None, Art). Arten:
#   wahl   Licht und Sonne erst bei der Auswahl
#   teil   das Lichtbild zeigt, was verwaltet wird, und ist immer zu sehen
#   offen  blasses Haus mit Fragezeichen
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
}
KARTEN_SIZES = "(max-width: 600px) 110px, 280px"
KARTE_ALT = re.compile(r'<svg class="choice-art".*?</svg>|<span class="choice-art choice-house.*?</span>', re.S)


def karte(bau, schritt, wert):
    name, grund, licht, art = KARTEN[schritt][wert]
    formen = {k[0] for k in KARTEN[schritt].values()}
    groesste = max(bau[f]["meter"] for f in formen)
    breite = round(98 * (bau[name]["meter"] / groesste) ** GEDAEMPFT, 1)
    teile = [img(bau, name, grund, "house-base", KARTEN_SIZES)]
    if licht:
        teile.append(img(bau, name, licht, "house-lit", KARTEN_SIZES))
    klasse = {"wahl": "", "teil": " is-part", "offen": " is-open"}[art]
    return f'<span class="choice-art choice-house{klasse}" style="--b:{breite}%" aria-hidden="true">{"".join(teile)}</span>'


def fragebogen(html, bau, datei):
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
