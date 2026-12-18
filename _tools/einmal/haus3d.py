#!/usr/bin/env python3
"""Ersetzt die gezeichnete Hausgrafik der Startseiten durch das gerenderte 3D-Haus.

Licht und Farbe zeigen, was verwaltet wird. Das Haus steht als helles, blasses Modell
auf der Seite; was PANI verwaltet, steht in der Sonne und in Farbe, und dort brennt
Licht. So bleibt die Logik der früheren Zeichnung (blass = nicht gemeint, farbig =
verwaltet), und die Seite bleibt hell.

Das Haus kommt aus Blender (Ordner Haus-3D neben dem Website-Ordner, Skript
haus_realistisch.py, Aufruf web_rendern.sh) in vier Bildern aus derselben Kamera:

  haus-aus.png        ohne Sonne unter bedecktem Himmel
  haus-weg.png        Haus und Grundstück in der Sonne, Treppenhaus beleuchtet, Wohnungen dunkel
  haus-miethaus.png   dazu Licht in allen Wohnungen
  haus-platte.png     nur die Grundplatte, daraus wird der Schatten auf der Seite
  umriss.json         Ecken der einen Wohnung in Bildkoordinaten

Daraus entstehen in assets/:

  haus-aus-<breite>.webp        das ganze Bild, blass gemacht, mit Schatten; liegt unten und bleibt sichtbar
  haus-weg-<breite>.webp        das ganze Bild in Sonne und Farbe
  haus-miethaus-<breite>.webp   Auflage auf "weg", enthält nur die erleuchteten Fenster
  haus-wohnung-<breite>.webp    Auflage auf "aus", die eine Wohnung aus dem Miethaus-Bild

Die Auflagen sind dort durchsichtig, wo sich nichts ändert. So bleiben die
Dateien klein. Alle Bilder werden gemeinsam auf den Inhalt zugeschnitten.

Aufruf:
  python _tools/einmal/haus3d.py <ordner mit den fünf Dateien> [vorsatz]

Der Vorsatz der Dateinamen ist "haus-"; mit "test-" lassen sich die kleinen
Probebilder einsetzen. Danach `python _tools/build.py`. Ein zweiter Lauf ändert
nichts mehr.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
BREITEN = (720, 1440)
SIZES = "(max-width: 860px) min(100vw, 600px), (max-width: 1440px) 55vw, 800px"  # Haus unter dem Titelbild, bis 680 px hoch
SAETTIGUNG, AUFHELLEN = 0.5, 0.12      # Grundbild: so viel Farbe bleibt, so weit geht es Richtung Weiß
SCHATTENFARBE = (25, 56, 45)           # --green-dark


def ungerade(wert):
    n = max(3, round(wert))
    return n if n % 2 else n + 1


def blass(bild):
    """Das Haus als helles Modell: weniger Farbe, etwas aufgehellt."""
    rgb = ImageEnhance.Color(bild.convert("RGB")).enhance(SAETTIGUNG)
    a = np.asarray(rgb).astype(np.float32)
    a += (255 - a) * AUFHELLEN
    aus = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
    aus.putalpha(bild.getchannel("A"))
    return aus


def schatten(platte, k):
    """Weicher Schatten der Grundplatte auf der Seite: eng an der Kante, dazu ein weiter Hof."""
    a = platte.getchannel("A")

    def lage(versatz, weich, staerke):
        s = Image.new("L", a.size, 0)
        s.paste(a, (0, round(versatz * k)))
        return np.asarray(s.filter(ImageFilter.GaussianBlur(weich * k))).astype(np.float32) * staerke

    alpha = np.clip(lage(7, 6, 0.20) + lage(30, 24, 0.17), 0, 255).astype(np.uint8)
    bild = np.zeros((a.height, a.width, 4), np.uint8)
    bild[..., :3] = SCHATTENFARBE
    bild[..., 3] = alpha
    return Image.fromarray(bild)


def auflage(bild, basis, schwelle, rand):
    """Macht ein Bild überall dort durchsichtig, wo es dem Grundbild gleicht."""
    a = np.asarray(bild).astype(np.int16)
    b = np.asarray(basis).astype(np.int16)
    anders = (np.abs(a[..., :3] - b[..., :3]).max(axis=2) > schwelle) & (a[..., 3] > 0)
    maske = Image.fromarray((anders * 255).astype(np.uint8))
    maske = maske.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))   # Körner entfernen
    maske = maske.filter(ImageFilter.MaxFilter(ungerade(rand))).filter(ImageFilter.GaussianBlur(rand / 3.5))
    return mit_maske(bild, maske)


def mit_maske(bild, maske):
    alpha = (np.asarray(maske).astype(np.float32) / 255 * np.asarray(bild)[..., 3]).astype(np.uint8)
    aus = np.asarray(bild).copy()
    aus[..., 3] = alpha
    aus[alpha == 0] = 0
    return Image.fromarray(aus)


def speichern(bild, stamm):
    hoehe = None
    for breite in BREITEN:
        klein = bild.resize((breite, round(breite * bild.height / bild.width)), Image.LANCZOS)
        ziel = ASSETS / f"{stamm}-{breite}.webp"
        klein.save(ziel, "WEBP", quality=80, method=6, alpha_quality=90)
        print(f"  {ziel.name}: {klein.width}x{klein.height}, {ziel.stat().st_size // 1024} KB")
        hoehe = klein.height
    return hoehe


def bilder(quelle, vorsatz):
    def lade(name):
        return Image.open(quelle / f"{vorsatz}{name}.png").convert("RGBA")

    aus, weg, miethaus, platte = lade("aus"), lade("weg"), lade("miethaus"), lade("platte")
    k = aus.width / 1600                                   # die Maße unten gelten für 1600 Pixel Breite

    # Gemeinsamer Zuschnitt auf den Inhalt; unten bleibt Platz für den Schatten.
    deckung = np.maximum.reduce([np.asarray(b)[..., 3] for b in (aus, weg, miethaus)])
    ys, xs = np.where(deckung > 8)
    rand, unten = round(14 * k), round(58 * k)
    x0, x1 = max(xs.min() - rand, 0), min(xs.max() + 1 + rand, aus.width)
    y0, y1 = max(ys.min() - rand, 0), ys.max() + 1
    groesse = (x1 - x0, y1 - y0 + unten)

    def schnitt(bild):
        neu = Image.new("RGBA", groesse, (0, 0, 0, 0))
        neu.paste(bild.crop((x0, y0, x1, y1)), (0, 0))
        return neu

    aus, weg, miethaus, platte = (schnitt(b) for b in (aus, weg, miethaus, platte))

    u = json.loads((quelle / "umriss.json").read_text(encoding="utf-8"))
    punkte = [(x * u["breite"] * k - x0, y * u["hoehe"] * k - y0) for x, y in u["wohnung"]]
    feld = Image.new("L", groesse, 0)
    ImageDraw.Draw(feld).polygon(punkte, fill=255)
    feld = feld.filter(ImageFilter.MaxFilter(ungerade(7 * k))).filter(ImageFilter.GaussianBlur(4 * k))

    hoehe = speichern(Image.alpha_composite(schatten(platte, k), blass(aus)), "haus-aus")
    speichern(weg, "haus-weg")
    speichern(auflage(miethaus, weg, 9, 25 * k), "haus-miethaus")
    speichern(mit_maske(miethaus, feld), "haus-wohnung")
    return hoehe, groesse, punkte


def block(hoehe, groesse, punkte):
    pfad = "M" + " L".join(f"{round(x)} {round(y)}" for x, y in punkte) + "Z"
    e = " " * 14

    def img(name, extra=""):
        quellen = ", ".join(f"assets/haus-{name}-{b}.webp {b}w" for b in BREITEN)
        return (f'{e}<img class="house-layer" data-house="{name}" src="assets/haus-{name}-{BREITEN[0]}.webp" '
                f'srcset="{quellen}" sizes="{SIZES}" width="{BREITEN[-1]}" height="{hoehe}" alt="" loading="lazy" decoding="async"{extra}>')

    return "\n".join([
        '<div class="property-house" aria-hidden="true">',
        img("aus"),
        img("weg"),
        img("miethaus"),
        img("wohnung"),
        f'{e}<svg class="house-outline" viewBox="0 0 {groesse[0]} {groesse[1]}" focusable="false">'
        f'<path class="single-outline" d="{pfad}" /></svg>',
        " " * 12 + "</div>",
    ])


ALT_SVG = re.compile(r'<svg xmlns="http://www\.w3\.org/2000/svg" viewBox="0 0 760 590" class="property-house".*?</svg>', re.S)
NEU_DIV = re.compile(r'<div class="property-house" aria-hidden="true">.*?</svg>\s*</div>', re.S)

CSS_HAUS = """.property-house {
  /* Gerendertes 3D-Haus, vier Bilder aus derselben Kamera, übereinander gelegt:
     das blasse Haus mit seinem Schatten, das Haus in Sonne und Farbe, die
     erleuchteten Fenster und die eine Wohnung. Die Auswahl schaltet das Licht. */
  position: relative;
  width: 100%;
  aspect-ratio: BREITE / HOEHE;
  max-height: 440px;
}
.house-layer,
.house-outline {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
}
/* Ohne :has bleibt das Haus im Licht stehen. */
.house-layer[data-house="miethaus"],
.house-layer[data-house="wohnung"] {
  opacity: 0;
}
.single-outline {
  fill: none;
  stroke: var(--green);
  stroke-width: 1.5px;
  stroke-dasharray: 5 4;
  stroke-linejoin: round;
  vector-effect: non-scaling-stroke;
  opacity: 0;
  transition: opacity 0.45s ease;
}
"""

MARKE = "  /* Hausgrafik: Licht zeigt, was verwaltet wird. */\n"
CSS_ZUSTAND = MARKE + """  .property-explorer .house-layer[data-house="weg"] {
    /* Ausschalten: Licht und Farbe blenden aus, erst danach fährt die Maske zurück. */
    opacity: 0;
    -webkit-mask: linear-gradient(to bottom, #000 40%, transparent 60%) 0 100% / 100% 300% no-repeat;
    mask: linear-gradient(to bottom, #000 40%, transparent 60%) 0 100% / 100% 300% no-repeat;
    transition:
      opacity 0.7s ease,
      -webkit-mask-position 0s linear 0.7s,
      mask-position 0s linear 0.7s;
  }
  .property-explorer:has([value="weg"]:checked) .house-layer[data-house="weg"],
  .property-explorer:has([value="miethaus"]:checked) .house-layer[data-house="weg"] {
    /* Einschalten: das Licht fällt vom Dach über die Fassade nach unten. */
    opacity: 1;
    -webkit-mask-position: 0 0;
    mask-position: 0 0;
    transition:
      opacity 0.4s ease,
      -webkit-mask-position 1.2s cubic-bezier(0.22, 0.61, 0.36, 1),
      mask-position 1.2s cubic-bezier(0.22, 0.61, 0.36, 1);
  }
  .property-explorer .house-layer[data-house="miethaus"] {
    -webkit-mask: linear-gradient(to top, #000 40%, transparent 60%) 0 0 / 100% 300% no-repeat;
    mask: linear-gradient(to top, #000 40%, transparent 60%) 0 0 / 100% 300% no-repeat;
    transition:
      opacity 0.5s ease,
      -webkit-mask-position 0s linear 0.5s,
      mask-position 0s linear 0.5s;
  }
  .property-explorer:has([value="miethaus"]:checked) .house-layer[data-house="miethaus"] {
    /* Die Wohnungen gehen von unten nach oben an, Geschoss für Geschoss. */
    opacity: 1;
    -webkit-mask-position: 0 100%;
    mask-position: 0 100%;
    transition:
      opacity 0.35s ease,
      -webkit-mask-position 1.3s cubic-bezier(0.22, 0.61, 0.36, 1) 0.15s,
      mask-position 1.3s cubic-bezier(0.22, 0.61, 0.36, 1) 0.15s;
  }
  .property-explorer .house-layer[data-house="wohnung"] {
    transition: opacity 0.5s ease;
  }
  .property-explorer:has([value="wohnung"]:checked) .house-layer[data-house="wohnung"] {
    opacity: 1;
    transition: opacity 0.9s ease 0.25s;
  }
  .property-explorer:has([value="wohnung"]:checked) .single-outline {
    opacity: 1;
    transition-delay: 0.6s;
  }
  @media (prefers-reduced-motion: no-preference) {
    /* Beim Öffnen der Seite geht das Licht einmal an. Die Bewegung endet im Zustand
       der Auswahl; ist die einzelne Wohnung gewählt, bleibt das Haus blass. */
    .property-explorer .house-layer[data-house="weg"] {
      animation: haus-licht-an 1.5s cubic-bezier(0.22, 0.61, 0.36, 1) 0.45s backwards;
    }
  }
  @keyframes haus-licht-an {
    from {
      opacity: 0;
      -webkit-mask-position: 0 100%;
      mask-position: 0 100%;
    }
    20% {
      opacity: 1;
    }
  }
}
"""


def seiten(neu):
    for name in ("index.html", "en.html"):
        pfad = ROOT / name
        text = pfad.read_bytes().decode("utf-8")
        muster = ALT_SVG if ALT_SVG.search(text) else NEU_DIV
        if not muster.search(text):
            sys.exit(f"{name}: Hausgrafik nicht gefunden")
        zeilenende = "\r\n" if "\r\n" in text else "\n"
        ersetzt = muster.sub(lambda m: neu.replace("\n", zeilenende), text, count=1)
        if ersetzt != text:
            pfad.write_bytes(ersetzt.encode("utf-8"))
            print(f"  {name}: Hausgrafik ersetzt")


def css(groesse):
    pfad = ASSETS / "home.css"
    text = pfad.read_bytes().decode("utf-8")
    zeilenende = "\r\n" if "\r\n" in text else "\n"
    t = text.replace("\r\n", "\n")
    a, b = t.index(".property-house {"), t.index(".property-caption {")
    t = t[:a] + CSS_HAUS.replace("BREITE", str(groesse[0])).replace("HOEHE", str(groesse[1])) + t[b:]
    alt = '  .property-explorer:has([value="weg"]:checked) .house-common {'
    a, b = t.index(MARKE if MARKE in t else alt), t.index(".home-switch {")
    t = t[:a] + CSS_ZUSTAND + t[b:]
    neu = t.replace("\n", zeilenende)
    if neu != text:
        pfad.write_bytes(neu.encode("utf-8"))
        print("  home.css: Regeln der Hausgrafik ersetzt")


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    quelle = Path(sys.argv[1])
    vorsatz = sys.argv[2] if len(sys.argv) == 3 else "haus-"
    print("Bilder:")
    hoehe, groesse, punkte = bilder(quelle, vorsatz)
    print("Seiten:")
    seiten(block(hoehe, groesse, punkte))
    css(groesse)


if __name__ == "__main__":
    main()
