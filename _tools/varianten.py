#!/usr/bin/env python3
"""Erzeugt aus einem großen Originalfoto die Varianten für die Website.

Die Originale liegen nicht im Repository (je 1 bis 15 MB). Sie stammen von
Wikimedia Commons, die Adressen stehen in README.md unter "Bilder". Aus einem
Original entstehen in assets/:

  <stamm>-<breite>.webp   je Zielbreite, Rezept wie bilder.py
                          (Pillow, LANCZOS, WEBP quality=80, method=6)
  <stamm>.jpg             Rückfall für Browser ohne WebP, 1280 Pixel breit

Vorhandene Dateien werden überschrieben. Zielbreiten über der Breite des
Originals werden ausgelassen.

Aufruf:
  python _tools/varianten.py <original> <stamm> <breiten> [zuschnitt]

  <breiten>    kommagetrennt, zum Beispiel 480,800,1280,1920
  [zuschnitt]  links,oben,rechts,unten als Anteil von 0 bis 1, zum Beispiel
               0,0.12,1,0.62 für den Streifen zwischen 12 und 62 Prozent Höhe

Danach die Bildblöcke in den Seiten anpassen (srcset, width, height) und
`python _tools/build.py` laufen lassen.
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
Image.MAX_IMAGE_PIXELS = None

RUECKFALL_BREITE = 1280


def skaliert(bild, breite):
    if breite == bild.width:
        return bild
    return bild.resize((breite, round(breite * bild.height / bild.width)), Image.LANCZOS)


def main():
    if len(sys.argv) not in (4, 5):
        print(__doc__)
        return 2
    original, stamm, breiten = sys.argv[1:4]
    assets = Path(__file__).resolve().parent.parent / "assets"
    bild = ImageOps.exif_transpose(Image.open(original)).convert("RGB")
    if len(sys.argv) == 5:
        links, oben, rechts, unten = (float(x) for x in sys.argv[4].split(","))
        bild = bild.crop(
            (
                round(links * bild.width),
                round(oben * bild.height),
                round(rechts * bild.width),
                round(unten * bild.height),
            )
        )
    print(f"Quelle nach Zuschnitt: {bild.width}x{bild.height}")
    for breite in (int(x) for x in breiten.split(",")):
        if breite > bild.width:
            print(f"ausgelassen, Original schmaler als {breite}")
            continue
        variante = skaliert(bild, breite)
        ziel = assets / f"{stamm}-{breite}.webp"
        variante.save(ziel, "WEBP", quality=80, method=6)
        print(f"{ziel.name}  {variante.width}x{variante.height}  {ziel.stat().st_size // 1024} KB")
    variante = skaliert(bild, min(RUECKFALL_BREITE, bild.width))
    ziel = assets / f"{stamm}.jpg"
    variante.save(ziel, "JPEG", quality=84, optimize=True, progressive=True)
    print(f"{ziel.name}  {variante.width}x{variante.height}  {ziel.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
