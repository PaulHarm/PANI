#!/usr/bin/env python3
"""Zeichnet die Berliner Stadtansicht des Footers: assets/footer-berlin.svg.

Aufruf:  python _tools/stadt.py            schreibt die Datei
         python _tools/stadt.py --check    schreibt nichts, Fehlercode 1 wenn veraltet

Die Zeichnung ist eine eigene, frei erfundene Ansicht in den PANI-Farben, kein
Abbild eines bestimmten Standorts. Sie ist als ruhiger, einfarbiger Stich
angelegt: Grün auf Papierton, nach hinten heller, Licht von links oben
(Schraffuren und Baumschatten liegen deshalb immer rechts unten).

Aufbau von vorn nach hinten:
- Querstraße mit Gehweg, Straßenbäumen, Laternen, Fußgängern und Radfahrern; rechts
  führt sie auf einer Brücke mit Brüstung über die Spree,
- eine Reihe Gründerzeithäuser mit wechselnder Traufhöhe, in der Mitte geöffnet,
- dort ein Platz mit zwei Rasenstücken und Brunnen vor dem Brandenburger Tor und drei
  Paar Linden in Flucht,
- dahinter der Tiergarten als geschlossenes Laubdach und zwei Reihen schlichter Häuser,
- am Horizont von West nach Ost Funkturm, Gedächtniskirche (Turmruine, Achteck,
  Glockenturm), Siegessäule, ein Baukran, Reichstag, Berliner Dom, Fernsehturm und
  Rotes Rathaus,
- rechts die Spree mit Ufermauer, Schiffen und Oberbaumbrücke.

Die Wahrzeichen folgen in Umriss und Verhältnissen den echten Bauten (Maße stehen
jeweils an der Funktion), sind aber vereinfacht gezeichnet.

Rücksichten auf die Seite: Der mobile Ausschnitt (object-position 68 %, bei 390 Pixeln
Breite etwa x 925 bis 1965) zeigt Kran, Tor, Dom und Fernsehturm und endet vor dem
Roten Rathaus. Die schwebende Mieterservice-Pille liegt am Seitenende auf der
Copyright-Leiste unter der Zeichnung; beim Scrollen gleitet sie über die rechte untere
Ecke (Brücke und Wasser), dort steht nichts Wichtiges.

Alles entsteht aus festen Zufallszahlen (SEED, je Bildteil eine eigene Folge, siehe
R in build); ein zweiter Lauf ergibt dieselbe Datei. Wer die Stadt anders haben will,
ändert SEED oder die Listen unten und lässt danach `python _tools/build.py` laufen.
"""
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "footer-berlin.svg"
SEED = 62
W, H = 2400, 800
G = 748  # Oberkante der Straße

PAPER = "#f7f8f5"
# Farben je Tiefe: vorn kräftig, nach hinten heller (Luftperspektive).
F = dict(k="F", ink="#19382d", fac="#ffffff", roof="#c9d8ca", glass="#dce7dd", dark="#254b3e", leaf="#254b3e", hi="#86a893", sh="#1a3a2e")
M = dict(k="M", ink="#3f6654", fac="#f4f7f2", roof="#d3dfd3", glass="#dde8de", dark="#4a7461", leaf="#487462", hi="#a5c0ae", sh="#3d6655")
B = dict(k="B", ink="#7b9a89", fac="#f5f7f3", roof="#dce6dc", glass="#e4ece4", dark="#8eab9a", leaf="#8aa998", hi="#c6d7ca", sh="#7d9d8c")
L = dict(k="L", ink="#587d6b", fac="#fafbf8", roof="#dbe5db", glass="#e1eae1", dark="#587d6b", leaf="#7d9f8c", hi="#bfd2c4")
# Zwischentöne derselben Familie
SKY = "#9db6a7"      # Wolken und Vögel
FAR = "#a9c1b2"      # fernes Ufer
MID = "#5f8472"      # Wasser auf halber Strecke
LAWN = "#e7efe7"     # Rasen und getönte Fassaden
# Linden in Flucht: von vorn (kräftig) nach hinten (blasser)
LIND = [F,
        dict(leaf="#2c5445", hi="#8fb09b", sh="#204335"),
        dict(leaf="#365f4f", hi="#98b7a3", sh="#2a4f40"),
        dict(leaf="#3f6a58", hi="#9fbca9", sh="#345c4b"),
        M, M]


def n(v):
    """Zahl kurz schreiben: höchstens eine Nachkommastelle."""
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    if s == "-0":
        s = "0"
    return s


def n2(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def rect(x, y, w, h):
    return f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z"


def attrs(a):
    return "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())


def path(d, **a):
    return f'<path d="{d}"{attrs(a)}/>'


def circle(x, y, r, **a):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"{attrs(a)}/>'


def ellipse(x, y, rx, ry, **a):
    return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}"{attrs(a)}/>'


def use(ref, x, y, **a):
    return f'<use href="#{ref}" x="{n(x)}" y="{n(y)}"{attrs(a)}/>'


def group(inner, **a):
    return f"<g{attrs(a)}>{''.join(inner)}</g>"


def place(inner, x, y, s=1.0, flip=False):
    t = f"translate({n(x)} {n(y)})"
    if flip:
        t += f" scale({n2(-s)} {n2(s)})"
    elif s != 1:
        t += f" scale({n2(s)})"
    return f'<g transform="{t}">{"".join(inner)}</g>'


def frange(a, b, step):
    v = a
    while v <= b:
        yield v
        v += step


# ---------------------------------------------------------------------------
# Muster (Schraffuren) und Symbole
# ---------------------------------------------------------------------------

# Baumformen: Breite, Höhe, Art (r rund, w breit, o hoch oval, p Pappel)
TREES = [(92, 118, "r"), (78, 104, "r"), (106, 110, "w"), (66, 96, "r"), (84, 126, "o"), (30, 128, "p")]
POPLAR = 5


def defs():
    out = []
    for c in (F, M, B, L):
        k, ink = c["k"], c["ink"]
        out.append(f'<pattern id="v{k}" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M1 0v4" stroke="{ink}" stroke-width=".7"/></pattern>')
        out.append(f'<pattern id="d{k}" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M-1 1l2-2M0 4l4-4M3 5l2-2" stroke="{ink}" stroke-width=".6"/></pattern>')
        out.append(f'<pattern id="h{k}" width="6" height="3" patternUnits="userSpaceOnUse"><path d="M0 1h6" stroke="{ink}" stroke-width=".55"/></pattern>')
        out.append(f'<pattern id="s{k}" width="8" height="6" patternUnits="userSpaceOnUse"><path d="M0 0q4 6 8 0M-4 3q4 6 8 0M4 3q4 6 8 0" fill="none" stroke="{ink}" stroke-width=".55"/></pattern>')
        out.append(f'<pattern id="g{k}" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 1h5M1 0v5" stroke="{ink}" stroke-width=".6"/></pattern>')
    # Fenster: Öffnung 16 x 28, Ursprung oben links. Glasfarbe kommt vom <use>.
    sill = "M-3 30.5h22"
    out.append(f'<g id="wa"><path d="{rect(0, 0, 16, 28)}"/><path d="M8 0v28M0 10h16{sill}" fill="none"/></g>')
    out.append(f'<g id="wb"><path d="M-4 -4.5L8 -12 20 -4.5z" fill="#fff"/><path d="{rect(0, 0, 16, 28)}"/><path d="M8 0v28M0 10h16{sill}" fill="none"/></g>')
    out.append(f'<g id="wc"><path d="M-4 -4h24M-3 -7h22" fill="none"/><path d="{rect(0, 0, 16, 28)}"/><path d="M8 0v28M0 10h16{sill}" fill="none"/></g>')
    out.append(f'<g id="wd"><path d="M0 28V7a8 8 0 0 1 16 0V28z"/><path d="M8 -1v29M0 11h16{sill}M-2.5 7a10.5 10.5 0 0 1 21 0" fill="none"/></g>')
    out.append(f'<g id="we"><path d="M-3 -4.5a11 6 0 0 1 22 0z" fill="#fff"/><path d="{rect(0, 0, 16, 28)}"/><path d="M8 0v28M0 10h16{sill}" fill="none"/></g>')
    # Gaube: Ursprung unten Mitte.
    out.append('<g id="dm"><path d="M-9 0V-13L0 -21 9 -13V0z" fill="#fff"/><path d="M-5 -1v-11h10v11zM0 -12v11M-11 -12L0 -22 11 -12" /></g>')
    # Balkon: Ursprung = Fensterecke oben links.
    out.append('<g id="bk"><path d="M-5 19h26v10h-26z" fill="#fff"/><path d="M-5 19h26M-2 19v10M1 19v10M4 19v10M7 19v10M10 19v10M13 19v10M16 19v10M19 19v10M-6 29.5h28" fill="none"/></g>')
    # Bäume: Krone erbt fill, Lichter erben stroke, Schatten erben color.
    for i, (tw, th, form) in enumerate(TREES):
        out.append(tree_symbol(f"t{i}", random.Random(SEED * 31 + i), tw, th, form))
    return "<defs>" + "".join(out) + "</defs>"


def crescent(cx, cy, r, dx=-.28, dy=-.32):
    """Schattensichel rechts unten an einem Laubballen."""
    ex, ey = dx * r, dy * r
    dl = math.hypot(ex, ey)
    mx, my = cx + ex / 2, cy + ey / 2
    h = math.sqrt(r * r - dl * dl / 4)
    ux, uy = -ey / dl, ex / dl
    ax, ay, bx, by = mx + h * ux, my + h * uy, mx - h * ux, my - h * uy
    return f"M{n(ax)} {n(ay)}A{n(r)} {n(r)} 0 1 1 {n(bx)} {n(by)}A{n(r)} {n(r)} 0 0 0 {n(ax)} {n(ay)}z"


def scallops(cx, cy, rho, a0, a1, rng, chord=7.0, bulge=3.4, skip=.18):
    """Bogenkette entlang eines Kreisbogens: das Licht auf einem Laubballen."""
    cnt = max(2, round((a1 - a0) * rho / chord))
    d, pen = "", False
    for j in range(cnt):
        if rng.random() < skip:
            pen = False
            continue
        ta, tb = a0 + (a1 - a0) * j / cnt, a0 + (a1 - a0) * (j + 1) / cnt
        tm = (ta + tb) / 2
        xa, ya = cx + rho * math.cos(ta), cy + rho * math.sin(ta)
        xb, yb = cx + rho * math.cos(tb), cy + rho * math.sin(tb)
        xm, ym = cx + (rho + bulge) * math.cos(tm), cy + (rho + bulge) * math.sin(tm)
        if not pen:
            d += f"M{n(xa)} {n(ya)}"
        d += f"Q{n(xm)} {n(ym)} {n(xb)} {n(yb)}"
        pen = True
    return d


def tree_symbol(tid, rng, tw, th, form):
    """Baum aus Laubballen. Jeder Ballen hat oben links Licht und rechts unten Schatten."""
    poplar = form == "p"
    cy = -th * (.56 if poplar else .63)
    rx, ry = tw / 2, th * (.44 if poplar else .36)
    # Umriss: Ellipse mit Buckeln
    sil = [ellipse(0, cy, rx * .74, ry * .78)]
    count = 20 if poplar else 13
    for i in range(count):
        a = 2 * math.pi * i / count + rng.uniform(-.14, .14)
        if poplar:
            r = rng.uniform(5.5, 8)
        else:
            r = rng.uniform(.19, .27) * tw * (.86 if math.sin(a) > .3 else 1)
        x = math.cos(a) * (rx - r) * rng.uniform(.95, 1.05)
        y = cy + math.sin(a) * (ry - r * .9) * rng.uniform(.95, 1.05)
        sil.append(circle(x, y, r))
    # Stamm mit Gabelung
    tr = 2.2 if poplar else 3.3
    trunk = (f"M{n(-tr * 1.5)} 0Q{n(-tr)} {n(cy * .12)} {n(-tr * .8)} {n(cy * .5)}L{n(-tw * .17)} {n(cy * .92)}L{n(-tr * .1)} {n(cy * .62)}"
             f"L{n(tw * .15)} {n(cy * .96)}L{n(tr * .8)} {n(cy * .46)}Q{n(tr)} {n(cy * .12)} {n(tr * 1.5)} 0z")
    # Laubballen von hinten oben nach vorn unten
    if poplar:
        spec = [(.1, -.66, .78), (-.16, -.32, .86), (.14, .04, .92), (-.12, .38, .9), (.1, .68, .72)]
    elif form == "w":
        spec = [(-.5, -.34, .4), (.02, -.5, .42), (.5, -.3, .38), (-.2, -.02, .42), (.3, .06, .4), (-.6, .26, .32), (.62, .3, .3), (.0, .5, .36)]
    elif form == "o":
        spec = [(-.2, -.6, .5), (.3, -.42, .46), (-.36, -.14, .5), (.26, .02, .52), (-.3, .36, .46), (.3, .46, .4)]
    else:
        spec = [(-.36, -.46, .46), (.34, -.44, .42), (-.02, -.1, .46), (-.56, .12, .38), (.54, .1, .38), (-.16, .48, .4), (.36, .5, .32)]
    balls = []
    for fx, fy, fr in spec:
        x = (fx + rng.uniform(-.05, .05)) * rx
        y = cy + (fy + rng.uniform(-.05, .05)) * ry
        r = fr * rx * rng.uniform(.94, 1.06)
        if poplar:
            r = min(r, rx * .95)
        lights = scallops(x, y, r * .78, math.radians(158), math.radians(304), rng, chord=5.4 if poplar else 7.2, bulge=2.6 if poplar else 3.6)
        if r > 13:
            lights += scallops(x - r * .06, y - r * .04, r * .42, math.radians(180), math.radians(300), rng, chord=6.4, bulge=3.2, skip=.3)
        balls.append(circle(x, y, r, stroke="none") + path(crescent(x, y, r), fill="currentColor", stroke="none"))
        if lights:
            balls.append(path(lights, fill="none"))
    return (f'<g id="{tid}" stroke-width="1.15" stroke-linecap="round"><g stroke="none"><path d="{trunk}"/>{"".join(sil)}</g>'
            f'{"".join(balls)}</g>')


def tree(x, y, s, rng, kind=None, c=None, sy=None):
    """Ein Baum. Ohne c kommen die Farben von der umgebenden Gruppe (siehe leaves).
    sy staucht oder streckt die Krone in der Höhe (breite, flache Kronen in der Ferne)."""
    kind = rng.randrange(5) if kind is None else kind
    col = f' fill="{c["leaf"]}" stroke="{c["hi"]}" color="{c["sh"]}"' if c else ""
    if sy is not None and abs(sy - s) > .005:
        sc = f" scale({n2(s)} {n2(sy)})"
    else:
        sc = "" if s == 1 else f" scale({n2(s)})"
    return f'<use href="#t{kind}" transform="translate({n(x)} {n(y)}){sc}"{col}/>'


def leaves(c, inner):
    return group(inner, fill=c["leaf"], stroke=c["hi"], color=c["sh"])


# ---------------------------------------------------------------------------
# Häuser
# ---------------------------------------------------------------------------

def front_house(w, rng, c, roof, nf=None):
    """Gründerzeithaus in Ansicht. Ursprung unten links, y nach oben negativ."""
    k = c["k"]
    gf, fh = 60, 46
    pick = rng.choice([3, 4, 4, 4, 5, 5])
    nf = nf or pick
    top = -(gf + nf * fh)
    o = []
    tone = rng.random()
    fac = c["fac"] if tone < .56 else (LAWN if tone < .84 else c["fac"])
    o.append(path(rect(0, top, w, -top), fill=fac))
    if tone >= .84:
        o.append(path(rect(0, top, w - 6, -top - gf), fill=f"url(#h{k})", stroke="none"))
    # Schattenstreifen rechts
    o.append(path(rect(w - 6, top, 6, -top), fill=f"url(#d{k})", stroke="none"))
    # Fensterachsen
    cols = max(3, int((w - 14) / 27))
    step = (w - 16) / cols
    xs = [8 + step * i + (step - 16) / 2 for i in range(cols)]
    # Erdgeschoss: Fugen
    rust = "".join(f"M1 {n(-y)}H{n(w - 7)}" for y in range(8, gf - 4, 8))
    o.append(path(rust, fill="none", stroke=c["roof"], stroke_width="1"))
    # Erker: ein oder zwei Achsen, endet unter dem obersten Geschoss mit einem Austritt
    bay = None
    if cols >= 4 and rng.random() < .75:
        if cols % 2 == 0:
            a = cols // 2 - 1
            bay = (a, a + 1)
        else:
            a = cols // 2
            bay = (a, a) if rng.random() < .6 or cols < 5 else (a - 1, a + 1)
        if rng.random() < .3 and cols >= 5:
            bay = (0, 1) if rng.random() < .5 else (cols - 2, cols - 1)
    bay_top = nf - 1
    if bay:
        bx0, bx1 = xs[bay[0]] - 6.5, xs[bay[1]] + 22.5
        by0, by1 = -gf - 3, -(gf + bay_top * fh)
        bw = bx1 - bx0
        # Konsole
        o.append(path(f"M{n(bx0)} {n(by0)}l5 8h{n(bw - 10)}l5 -8z", fill=c["roof"]))
        o.append(path(f"M{n(bx0 + 9)} {n(by0)}v8M{n(bx1 - 9)} {n(by0)}v8", fill="none", stroke_width="1"))
        o.append(path(rect(bx0, by1, bw, by0 - by1), fill="#fff"))
        o.append(path(rect(bx1 - 4.5, by1, 4.5, by0 - by1), fill=f"url(#d{k})", stroke="none"))
        # Geschossbänder des Erkers
        bands = "".join(f"M{n(bx0 - 1.5)} {n(-(gf + f * fh))}h{n(bw + 3)}" for f in range(1, bay_top))
        if bands:
            o.append(path(bands, fill="none", stroke_width="1.1"))
        # Austritt mit Geländer
        o.append(path(rect(bx0 - 2.5, by1 - 2.5, bw + 5, 3), fill="#fff"))
        o.append(path(rect(bx0 - 1, by1 - 11.5, bw + 2, 9), fill="#fff") + path(rect(bx0 - 1, by1 - 11.5, bw + 2, 9), fill=f"url(#v{k})", stroke="none"))
    # Gurtgesims
    o.append(path(rect(-2, -gf - 4, w + 4, 4.5), fill="#fff"))
    # Obergeschosse
    styles = ["wb", "wc", "wa", "wa", "wd"]
    if rng.random() < .4:
        styles = ["we", "wc", "wa", "wa", "wd"]
    arch_top = rng.random() < .35
    wins, darks, balc, front = [], [], [], []
    for f in range(nf):
        y = -(gf + f * fh) - 38
        ref = styles[min(f, 3)]
        if f == nf - 1 and arch_top:
            ref = "wd"
        for i, x in enumerate(xs):
            in_bay = bay and bay[0] <= i <= bay[1]
            near_bay = bay and bay[0] - 1 <= i <= bay[1] + 1
            r = "wa" if in_bay and f < bay_top and ref in ("wb", "we") else ref
            if in_bay and f == bay_top:
                r = "wa"
            (darks if rng.random() < .13 else wins).append(use(r, x, y))
            if not near_bay and f in (1, 2) and rng.random() < .16:
                balc.append(use("bk", x, y))
    o.append(group(wins, fill=c["glass"]))
    if darks:
        o.append(group(darks, fill=c["roof"]))
    if bay:
        # Geländer des Austritts vor den Fenstern
        o.append(path(rect(bx0 - 1, by1 - 11.5, bw + 2, 9), fill="#fff") + path(rect(bx0 - 1, by1 - 11.5, bw + 2, 9), fill=f"url(#v{k})", stroke="none")
                 + path(f"M{n(bx0 - 2.5)} {n(by1 - 11.5)}h{n(bw + 5)}", fill="none"))
    if balc:
        o.append("".join(balc))
    # Erdgeschoss: Tür und Fenster oder Laden
    door = rng.choice([0, cols - 1, cols // 2]) if not bay else rng.choice([0, cols - 1])
    shop = rng.random() < .45
    gy = -44
    ground = []
    for i, x in enumerate(xs):
        if i == door:
            ground.append(path(f"M{n(x - 3)} 0V-34a11 11 0 0 1 22 0V0z", fill=c["dark"]))
            ground.append(path(f"M{n(x + 8)} -44V0M{n(x - 3)} -34h22M{n(x + 1)} -28v22h3.5v-22zM{n(x + 11.5)} -28v22h3.5v-22z", fill="none", stroke=c["hi"], stroke_width=".9"))
        elif shop:
            continue
        else:
            ground.append(use("wd", x, gy + 6, fill=c["glass"]))
    if shop:
        runs, cur = [], []
        for i in range(cols):
            if i == door:
                if cur:
                    runs.append(cur)
                cur = []
            else:
                cur.append(i)
        if cur:
            runs.append(cur)
        for run in runs:
            x0, x1 = xs[run[0]] - 3, xs[run[-1]] + 19
            ground.append(path(rect(x0, -42, x1 - x0, 36), fill=c["glass"]))
            ground.append(path("".join(f"M{n(xs[i] + 21)} -42v36" for i in run[:-1]) + f"M{n(x0)} -34H{n(x1)}M{n(x0)} -11H{n(x1)}", fill="none"))
            if rng.random() < .7:
                # Markise
                aw = f"M{n(x0 - 1)} -44h{n(x1 - x0 + 2)}l3 10{''.join('q-2.5 4 -5 0' for _ in range(int((x1 - x0 + 8) / 5)))}z"
                ground.append(path(aw, fill="#fff"))
                ground.append(path(aw, fill=f"url(#v{k})", stroke="none"))
    o.append("".join(ground))
    # Sockel
    o.append(path(f"M0 -5H{n(w)}", fill="none"))
    # Hauptgesims mit Zahnschnitt
    o.append(path(rect(-4, top - 8, w + 8, 8), fill="#fff"))
    o.append(path(f"M0 {n(top + 2.5)}H{n(w)}", fill="none", stroke_dasharray="2 3", stroke_width="2.2"))
    # Dach
    ry = top - 8
    if roof == "mansard" or roof == "tower":
        rh = rng.choice([34, 38, 42])
        d = f"M-2 {n(ry)}L7 {n(ry - rh)}H{n(w - 7)}L{n(w + 2)} {n(ry)}z"
        o.append(path(d, fill=c["roof"]) + path(d, fill=f"url(#v{k})", stroke="none"))
        o.append(path(f"M5.5 {n(ry - rh + 5)}H{n(w - 5.5)}", fill="none", stroke_width="1"))
        dms = [use("dm", x + 8, ry - 2) for i, x in enumerate(xs) if (i % 2 == cols % 2 or cols < 4) and 14 < x < w - 30]
        tx = None
        if roof == "tower":
            tx = 3 if rng.random() < .5 else w - 37
            dms = [use("dm", x + 8, ry - 2) for i, x in enumerate(xs) if (i % 2 == cols % 2 or cols < 4) and 14 < x < w - 30 and not tx - 12 < x + 8 < tx + 46]
        o.append("".join(dms))
        o.append(chimneys(w, ry - rh, rng, c, avoid=(tx - 8, tx + 42) if tx is not None else None))
        if roof == "tower":
            # Eckturm mit welscher Haube
            o.append(path(rect(tx, ry - 30, 34, 30), fill="#fff"))
            o.append(path(rect(tx + 28, ry - 30, 6, 30), fill=f"url(#d{k})", stroke="none"))
            o.append(use("wd", tx + 9, ry - 27, fill=c["glass"]))
            dome = f"M{n(tx - 3)} {n(ry - 30)}h40l-3 -5c2 -16 -8 -24 -17 -40c-9 16 -19 24 -17 40z"
            o.append(path(dome, fill=c["roof"]) + path(dome, fill=f"url(#s{k})", stroke="none"))
            o.append(path(f"M{n(tx + 17)} {n(ry - 75)}v-15", fill="none"))
            o.append(circle(tx + 17, ry - 78, 2.6, fill=c["dark"]))
    elif roof == "gable":
        # geschweifter Giebel in der Mitte, flaches Dach daneben
        rh = 20
        d = f"M-2 {n(ry)}L5 {n(ry - rh)}H{n(w - 5)}L{n(w + 2)} {n(ry)}z"
        o.append(path(d, fill=c["roof"]) + path(d, fill=f"url(#s{k})", stroke="none"))
        cx, gw = w / 2, min(w * .36, 42)
        aw = gw - 13
        gab = (f"M{n(cx - gw)} {n(ry)}v-6a10 12 0 0 0 10 -12h3v-4a{n(aw)} 22 0 0 1 {n(2 * aw)} 0v4h3a10 12 0 0 0 10 12v6z")
        o.append(path(gab, fill="#fff"))
        o.append(path(f"M{n(cx + aw - 5)} {n(ry - 22)}h8v4a10 12 0 0 0 10 12v6h-6v-5q-9 -2 -12 -17z", fill=f"url(#d{k})", stroke="none"))
        o.append(ellipse(cx, ry - 31, 5, 6.5, fill=c["glass"]))
        o.append(path(f"M{n(cx - aw - 5)} {n(ry - 22)}h{n(2 * aw + 10)}M{n(cx - gw + 3)} {n(ry - 5)}h{n(2 * gw - 6)}", fill="none"))
        o.append(path(rect(cx - 12, ry - 18, 7, 10) + rect(cx + 5, ry - 18, 7, 10), fill=c["glass"], stroke_width="1"))
        o.append(path(f"M{n(cx)} {n(ry - 44)}v-6", fill="none") + circle(cx, ry - 51.5, 2, fill=c["dark"]))
        o.append(chimneys(w, ry - rh, rng, c, avoid=(cx - gw - 6, cx + gw + 6)))
    else:  # steiles Ziegeldach mit Zwerchhaus
        rh = rng.choice([44, 50])
        d = f"M-3 {n(ry)}L{n(w * .12)} {n(ry - rh)}H{n(w * .88)}L{n(w + 3)} {n(ry)}z"
        o.append(path(d, fill=c["roof"]) + path(d, fill=f"url(#s{k})", stroke="none"))
        cx = w / 2
        o.append(path(f"M{n(cx - 22)} {n(ry)}V{n(ry - 26)}L{n(cx)} {n(ry - 48)}L{n(cx + 22)} {n(ry - 26)}V{n(ry)}z", fill="#fff"))
        o.append(path(rect(cx - 6, ry - 28, 12, 19), fill=c["glass"]) + path(f"M{n(cx)} {n(ry - 28)}v19M{n(cx - 6)} {n(ry - 21)}h12M{n(cx - 8)} {n(ry - 7)}h16", fill="none", stroke_width="1"))
        o.append(path(f"M{n(cx - 26)} {n(ry - 24)}L{n(cx)} {n(ry - 51)}L{n(cx + 26)} {n(ry - 24)}", fill="none"))
        o.append(chimneys(w, ry - rh, rng, c, avoid=(cx - 30, cx + 30)))
    return o, -ry


def chimneys(w, y, rng, c, avoid=None):
    def free(x, pad):
        return not (avoid and avoid[0] - pad < x < avoid[1])
    out = []
    for _ in range(rng.choice([1, 2, 2, 3])):
        x = rng.uniform(12, w - 24)
        if not free(x, 12):
            continue
        hgt = rng.uniform(10, 17)
        out.append(path(rect(x, y - hgt, 10, hgt + 1), fill="#fff") + path(rect(x, y - hgt, 10, hgt + 1), fill=f"url(#h{c['k']})", stroke="none") + path(f"M{n(x - 1.5)} {n(y - hgt)}h13", fill="none"))
    if rng.random() < .25:
        x = rng.uniform(20, w - 20)
        if free(x, 8):
            out.append(path(f"M{n(x)} {n(y)}v-22M{n(x - 6)} {n(y - 22)}h12M{n(x - 4)} {n(y - 17)}h8", fill="none", stroke_width="1"))
    return "".join(out)


def mid_house(w, rng, c):
    """Schlichtes Haus der hinteren Reihen. Ursprung unten links."""
    k = c["k"]
    gf, fh = 30, 28
    nf = rng.choice([3, 4, 4, 5])
    top = -(gf + nf * fh)
    o = [path(rect(0, top, w, -top), fill=c["fac"])]
    o.append(path(rect(w - 7, top, 7, -top), fill=f"url(#d{k})", stroke="none"))
    cols = max(2, int((w - 10) / 19))
    step = (w - 12) / cols
    win = ""
    for f in range(nf + 1):
        y = top + 9 + f * fh
        for i in range(cols):
            x = 6 + step * i + (step - 9) / 2
            win += rect(x, y, 9, 15)
    o.append(path(win, fill=c["glass"], stroke_width="1"))
    o.append(path(f"M-2 {n(top)}H{n(w + 2)}M0 {n(-gf + 2)}H{n(w)}", fill="none"))
    kind = rng.choice(["m", "m", "g", "f"])
    if kind == "m":
        rh = rng.uniform(22, 30)
        d = f"M-2 {n(top)}L6 {n(top - rh)}H{n(w - 6)}L{n(w + 2)} {n(top)}z"
        o.append(path(d, fill=c["roof"]) + path(d, fill=f"url(#v{k})", stroke="none"))
        dm = "".join(rect(6 + step * i + (step - 9) / 2, top - 15, 9, 11) for i in range(cols) if i % 2 == 0)
        o.append(path(dm, fill="#fff", stroke_width="1"))
    elif kind == "g":
        rh = rng.uniform(26, 38)
        d = f"M-3 {n(top)}L{n(w / 2)} {n(top - rh)}L{n(w + 3)} {n(top)}z"
        o.append(path(d, fill=c["roof"]) + path(d, fill=f"url(#s{k})", stroke="none"))
        o.append(circle(w / 2, top - rh * .4, 4, fill=c["glass"]))
    else:
        rh = 6
        o.append(path(rect(-2, top - 6, w + 4, 6), fill="#fff"))
    # Schornsteine: auf dem First, beim Giebeldach an der Dachschräge
    for _ in range(rng.choice([1, 2])):
        x = rng.uniform(8, w - 20)
        hgt = rng.uniform(8, 13)
        if kind == "g":
            ridge = top - rh * (1 - abs(x + 4 - w / 2) / (w / 2 + 3))
            o.insert(3, path(rect(x, ridge - hgt, 8, hgt + 8), fill=c["fac"]))
        else:
            o.append(path(rect(x, top - rh - hgt, 8, hgt), fill=c["fac"]))
    return o, -top + rh


# ---------------------------------------------------------------------------
# Wahrzeichen (Ursprung jeweils unten Mitte)
# ---------------------------------------------------------------------------

def fernsehturm(c):
    """Fernsehturm: Betonschaft, unten etwa sechs Hundertstel der Höhe breit, Kugel mit gut
    einem Zehntel der Höhe als Durchmesser auf knapp drei Fünfteln, darüber ein kurzer
    Schaftrest und die rot-weiß gebänderte Antenne (hier dunkel und hell)."""
    k = c["k"]
    o = []
    hgt = 500
    r = 26
    sy = -hgt * .58  # Kugelmitte
    o.append(path(f"M-15 0L-5 {n(sy + r - 4)}h10L15 0z", fill=c["fac"]))
    o.append(path(f"M4.5 0L1.8 {n(sy + r - 4)}h3.2L15 0z", fill=f"url(#d{k})", stroke="none"))
    o.append(path(f"M-2 0V{n(sy + r - 4)}", fill="none", stroke_width=".8"))
    # Kugel mit Fensterband knapp unter der Mitte
    o.append(circle(0, sy, r, fill=c["fac"]))
    o.append(f'<path d="M5 {n(sy - r * .98)}a{r} {r} 0 0 1 0 {n(2 * r * .98)}a{r * 1.55} {r * 1.55} 0 0 0 0 {n(-2 * r * .98)}z" fill="url(#d{k})" stroke="none"/>')
    bands = ""
    for dy, sag in ((-17, 4), (-8, 5.5), (11, 6), (18, 4)):
        hw = math.sqrt(r ** 2 - dy ** 2)
        bands += f"M{n(-hw)} {n(sy + dy)}q{n(hw)} {sag} {n(2 * hw)} 0"
    o.append(path(bands, fill="none", stroke_width=".9"))
    w0 = math.sqrt(r ** 2 - 1.5 ** 2)
    o.append(path(f"M{n(-w0)} {n(sy + 1.5)}q{n(w0)} 6.4 {n(2 * w0)} 0v5.4q{n(-w0)} 6.4 {n(-2 * w0)} 0z", fill=c["dark"], stroke="none"))
    # Schaftrest und Antenne
    o.append(path(f"M-6 {n(sy - r + .6)}l1.2 -9h9.6l1.2 9", fill=c["fac"]))
    o.append(path(rect(-4.8, sy - r - 34, 9.6, 25), fill=c["fac"]) + path(rect(-4.8, sy - r - 34, 9.6, 25), fill=f"url(#h{k})", stroke="none"))
    ay = sy - r - 34
    o.append(path(rect(-2.8, ay - 96, 5.6, 96), fill=c["fac"]))
    o.append(path("".join(rect(-2.8, ay - 96 + i * 16, 5.6, 8) for i in range(6)), fill=c["dark"], stroke="none"))
    o.append(path(f"M0 {n(ay - 96)}V{n(-hgt)}", fill="none", stroke_width="1.5"))
    return o


def funkturm(c):
    """Funkturm: schlanker Stahlfachwerkturm, unten gut ein Siebtel so breit wie hoch, mit
    dem breiten Restaurant auf gut einem Drittel und der Aussichtsplattform auf fünf Sechsteln
    der Höhe. Die Füße stehen auf vier Sockeln."""
    o = []
    hgt = 300

    def hw(t):
        return 20 * (1 - t) ** 1.3 + 3.4
    lv = [0, .06, .13, .2, .27, .34, .4, .47, .54, .61, .68, .76, .84]
    d = ""
    ts = [i / 30 * .84 for i in range(31)]
    left = "M" + " L".join(f"{n(-hw(t))} {n(-hgt * t)}" for t in ts)
    right = "M" + " L".join(f"{n(hw(t))} {n(-hgt * t)}" for t in ts)
    for a, b in zip(lv, lv[1:]):
        ya, yb, wa_, wb_ = -hgt * a, -hgt * b, hw(a), hw(b)
        d += f"M{n(-wa_)} {n(ya)}L{n(wb_)} {n(yb)}M{n(wa_)} {n(ya)}L{n(-wb_)} {n(yb)}M{n(-wb_)} {n(yb)}H{n(wb_)}"
    o.append(path(left + right, fill="none", stroke_width="1.8"))
    o.append(path(d, fill="none", stroke_width=".85"))
    # Bogen zwischen den Füßen und die Sockel
    o.append(path(f"M{n(-hw(.06))} {n(-hgt * .06)}Q0 {n(-hgt * .1)} {n(hw(.06))} {n(-hgt * .06)}", fill="none", stroke_width=".9"))
    o.append(path(rect(-hw(0) - 4, -4, 8, 4) + rect(hw(0) - 4, -4, 8, 4), fill=c["fac"], stroke_width=".9"))
    # Restaurant und Plattform
    ry = -hgt * .37
    o.append(path(f"M-21 {n(ry)}l3 7h36l3 -7v-10h-42z", fill=c["fac"]))
    o.append(path(f"M-19 {n(ry - 5)}h38", fill="none", stroke_dasharray="3 2", stroke_width="3.2", stroke=c["dark"]))
    py = -hgt * .84
    o.append(path(f"M-10 {n(py)}h20v-9h-20z", fill=c["fac"]))
    o.append(path(f"M-8 {n(py - 4.5)}h16", fill="none", stroke_dasharray="2 2", stroke_width="2.2", stroke=c["dark"]))
    o.append(path(f"M-6 {n(py - 9)}L-3 {n(py - 24)}h6L6 {n(py - 9)}", fill=c["fac"]))
    o.append(path(f"M0 {n(py - 24)}V{n(-hgt)}", fill="none", stroke_width="1.5"))
    return o


def gedaechtniskirche(c):
    """Kaiser-Wilhelm-Gedächtniskirche: die Ruine des alten Hauptturms mit dem
    abgebrochenen, hohlen Helm, davor die niedrige Gedenkhalle, links das flache Achteck
    und rechts der schlanke Sechseckturm der neuen Kirche (beide mit Wabengitter).

    Maße nach dem Bau: Achteck etwa halb so breit und knapp ein Drittel so hoch wie die
    Ruine, der Glockenturm gut drei Viertel so hoch.
    """
    k = c["k"]
    o = []
    # Achteck: drei sichtbare Seiten, flaches Dach
    ox0, ox1, oh = -114, -42, 44
    o.append(path(rect(ox0, -oh, ox1 - ox0, oh), fill=c["fac"]) + path(rect(ox0, -oh, ox1 - ox0, oh), fill=f"url(#g{k})", stroke="none"))
    e1, e2 = ox0 + 15, ox1 - 15
    o.append(path(rect(e2, -oh, ox1 - e2, oh), fill=f"url(#d{k})", stroke="none"))
    o.append(path(f"M{e1} -{oh}V0M{e2} -{oh}V0M{ox0 - 2} -{oh}h{ox1 - ox0 + 4}M{ox0} -{oh + 3}h{ox1 - ox0}", fill="none"))
    o.append(path(rect(ox0 + 2, -oh - 3, ox1 - ox0 - 4, 3), fill=c["fac"], stroke="none"))
    o.append(path(f"M{ox0} -{oh - 6}H{ox1}", fill="none", stroke_width=".6"))
    # Glockenturm: Sechseck, drei Seiten sichtbar
    bx, bw, bh = 46, 24, 114
    o.append(path(rect(bx - bw / 2, -bh, bw, bh), fill=c["fac"]) + path(rect(bx - bw / 2, -bh, bw, bh), fill=f"url(#g{k})", stroke="none"))
    o.append(path(rect(bx + bw / 4, -bh, bw / 4, bh), fill=f"url(#d{k})", stroke="none"))
    o.append(path(f"M{n(bx - bw / 4)} -{bh}V0M{n(bx + bw / 4)} -{bh}V0M{n(bx - bw / 2 - 1.5)} -{bh}h{bw + 3}", fill="none"))
    o.append(path(f"M{bx} -{bh}v-12M{bx - 3.5} -{bh + 8}h7", fill="none", stroke_width="1.1"))
    # Gedenkhalle vor dem Turm mit Pultdächern
    o.append(path("M-30 0V-22h4l1.4 -3 2 2.2 1.6 -4 4 2.6V0zM30 0V-22h-4l-1.6 -2.4 -2.2 3 -1.4 -3.6 -3.8 1.6V0z", fill=c["fac"]))
    o.append(path("M-26 -5V-14a2.6 2.6 0 0 1 5.2 0V-5zM20.8 -5V-14a2.6 2.6 0 0 1 5.2 0V-5z", fill=c["dark"], stroke="none"))
    o.append(path("M24 0V-22h6V0z", fill=f"url(#d{k})", stroke="none"))
    # Turmschaft
    o.append(path(rect(-17, -104, 34, 104), fill=c["fac"]))
    o.append(path(rect(9, -104, 8, 104), fill=f"url(#d{k})", stroke="none"))
    o.append(path("M-17 -40h34M-17 -88h34M-11 -104V-40M11 -104V-40", fill="none", stroke_width=".7"))
    o.append(path("M-7 0V-18a7 7 0 0 1 14 0V0z", fill=c["dark"]))
    o.append(circle(0, -30, 5.5, fill=c["glass"], stroke_width=".8"))
    o.append(path("M-8 -50V-74a3.5 3.5 0 0 1 7 0V-50zM1 -50V-74a3.5 3.5 0 0 1 7 0V-50z", fill=c["dark"]))
    o.append(path("M-6 -91v-6M0 -91v-6M6 -91v-6", fill="none", stroke_width="1.4"))
    # Ecktürmchen, das rechte ohne Spitze
    o.append(path("M-21 -104v-12l4 -8 4 8v12zM13 -104v-12h8v12z", fill=c["fac"]))
    o.append(path("M14.5 -116l1.8 -3 1.6 2 1.6 -2.6 1.5 3.6", fill="none", stroke_width=".8"))
    # Abgebrochener, hohler Helm: breit und stumpf, der Rand ausgezackt, vorn ausgebrochen
    stump = ("M-15.5 -104C-15.6 -114 -14.6 -124 -12.6 -132L-11 -138.5L-9.2 -134L-7.6 -140L-5.6 -133.5L-3.6 -136"
             "L-2 -129L.6 -131.5L2.4 -126L4.6 -129.5L6.4 -123L8.6 -126L10.2 -119L12 -121C13.6 -114 15 -110 15.5 -104z")
    o.append(path(stump, fill=c["fac"]))
    o.append(path("M7 -104L7 -124L8.6 -126L10.2 -119L12 -121C13.6 -114 15 -110 15.5 -104z", fill=f"url(#d{k})", stroke="none"))
    o.append(path("M-7.4 -116L-7.2 -130L-5.6 -133.5L-3.6 -136L-2 -129L.6 -131.5L2.4 -126L4.6 -129.5L4.4 -116z", fill=c["dark"], stroke="none"))
    o.append(path("M-11.6 -106L-10.6 -134M8.6 -106L8.8 -124", fill="none", stroke_width=".6"))
    # Giebel vor dem Helm mit Schallarkade
    o.append(path("M-17 -104L0 -121L17 -104z", fill=c["fac"]))
    o.append(path("M-4.6 -105V-111a4.6 4.6 0 0 1 9.2 0V-105z", fill=c["dark"], stroke="none"))
    o.append(path("M-19 -104h38", fill="none", stroke_width="1.6"))
    return o


def viktoria(c):
    """Geflügelte Siegesgöttin mit Kranz und Standarte. Ursprung Fußpunkt."""
    d = ("M-5.5 0L-3 -15.5L-3.6 -22h7.2L3 -15.5L6.5 0z"
         "M-2.6 -25.8a2.6 2.6 0 1 1 5.2 0a2.6 2.6 0 1 1 -5.2 0"
         "M-2.4 -21C-7 -18.5 -13 -20.5 -18 -28.5C-12 -27.5 -7 -27 -2.6 -24.5z"
         "M2.6 -24.5C7 -27 12 -27.5 18 -28.5C13 -20.5 7 -18.5 2.4 -21z")
    return [path(d, fill=c["dark"], stroke="none"),
            path("M-2.6 -22L-6.2 -33M7 -1V-40M4.6 -36h4.8", fill="none", stroke=c["dark"], stroke_width="1.4"),
            circle(-7, -36.6, 3.1, fill="none", stroke=c["dark"], stroke_width="1.3"),
            circle(7, -42, 1.9, fill=c["dark"], stroke="none")]


def siegessaeule(c):
    k = c["k"]
    o = []
    # Sockel und runde Säulenhalle
    o.append(path(rect(-31, -15, 62, 15), fill=c["fac"]))
    o.append(path(rect(-25, -12, 50, 8.5), fill="none", stroke_width=".8"))
    o.append(path(rect(-23, -43, 46, 28), fill=c["glass"]))
    cols = "".join(rect(23 * math.sin(math.radians(a)) - 1.6, -43, 3.2, 28) for a in (-66, -44, -22, 0, 22, 44, 66))
    o.append(path(cols, fill="#fff", stroke_width=".8"))
    o.append(path(rect(-25.5, -48, 51, 5), fill=c["fac"]))
    o.append(path(rect(-12, -53, 24, 5), fill=c["fac"]))
    # Schaft in vier Trommeln, nach oben verjüngt
    o.append(path("M-9 -53L-7 -158h14L9 -53z", fill=c["fac"]))
    o.append(path("M3.6 -53L3 -158h4L9 -53z", fill=f"url(#d{k})", stroke="none"))
    o.append(path("M-4.6 -53L-3.6 -158M-.4 -53V-158", fill="none", stroke_width=".7"))
    rings = ""
    for y in (-80, -106, -132):
        hw = 9 - 2 * (-y - 53) / 105 + 1.6
        rings += rect(-hw, y - 1.6, 2 * hw, 3.2)
    o.append(path(rings, fill=c["fac"]))
    # Kapitell mit Aussichtsplattform
    o.append(path("M-7.5 -158h15l4 -7h-23z", fill=c["fac"]))
    o.append(path(rect(-12, -170.5, 24, 5.5), fill=c["fac"]) + path(rect(-12, -170.5, 24, 5.5), fill=f"url(#v{k})", stroke="none"))
    o.append(path(rect(-4.5, -177, 9, 6.5), fill=c["fac"]))
    o.append(place(viktoria(c), 0, -177, 1))
    return o


def reichstag(c):
    k = c["k"]
    o = []
    # Kuppel (steht hinter dem Giebel)
    o.append(path(rect(-31, -66, 62, 10), fill=c["fac"]))
    o.append(path("M-30 -66a30 36 0 0 1 60 0z", fill=c["glass"]))
    ribs = "M0 -102V-66" + "".join(f"M0 -102A{abs(x)} 36 0 0 {0 if x < 0 else 1} {x} -66" for x in (-21, -11, 11, 21))
    o.append(path(ribs + "M-28.6 -77q28.6 6 57.2 0M-23.6 -88q23.6 5 47.2 0", fill="none", stroke_width=".8"))
    o.append(path(rect(-5, -107, 10, 5.5), fill=c["fac"]))
    o.append(path("M-7 -107h14M0 -107v-7", fill="none"))
    # Hauptbau mit zwei Fensterreihen
    o.append(path(rect(-112, -56, 224, 56), fill=c["fac"]))
    xs = list(range(-99, -44, 11)) + list(range(49, 104, 11))
    win = "".join(f"M{x} -29V-43a3 3 0 0 1 6 0V-29z" + rect(x, -19, 6, 10) for x in xs)
    o.append(path(win, fill=c["glass"], stroke_width=".9"))
    o.append(path("M-112 -24h224M-106 -60h212", fill="none", stroke_width=".9"))
    o.append(path("M-104 -58h62M42 -58h62", fill="none", stroke_dasharray="1.2 2.6", stroke_width="3"))
    # Ecktürme mit Fahnen
    for x in (-130, 104):
        o.append(path(rect(x, -76, 26, 76), fill=c["fac"]))
        o.append(path(rect(x + 19, -76, 7, 76), fill=f"url(#d{k})", stroke="none"))
        o.append(path(rect(x - 2, -82, 30, 6), fill=c["fac"]) + path(rect(x + 3, -88, 20, 6), fill=c["fac"]))
        o.append(path(f"M{x + 9} -44V-61a4 4 0 0 1 8 0V-44z" + rect(x + 9.5, -22, 7, 12), fill=c["glass"], stroke_width=".9"))
        o.append(path(f"M{x} -30h26", fill="none", stroke_width=".9"))
        o.append(path(f"M{x + 13} -88v-18l9 2.8-9 2.8", fill=c["fac"], stroke_width="1"))
    # Portikus: sechs Säulen, Gebälk, Giebel
    o.append(path(rect(-40, -56, 80, 56), fill=c["fac"]))
    o.append(path(rect(-36, -50, 72, 44), fill=c["glass"], stroke="none"))
    o.append(path("".join(rect(-36 + i * 13.4, -50, 5, 44) for i in range(6)), fill="#fff", stroke_width=".9"))
    o.append(path("M-42 -6h84M-45 -3h90", fill="none", stroke_width=".9"))
    o.append(path(rect(-42, -58, 84, 8), fill=c["fac"]))
    o.append(path("M-46 -58L0 -81 46 -58z", fill=c["fac"]))
    o.append(path("M-34 -60.5L0 -77 34 -60.5z", fill="none", stroke_width=".8"))
    return o


def brandenburger_tor(c):
    """Tor mit sechs schlanken dorischen Säulen, breiterer Mitteldurchfahrt, Triglyphenfries,
    gestufter Attika, Quadriga und den beiden kleinen Torhäusern.

    Maße nach dem Bau: Säulen etwa neunmal so hoch wie dick und gut zwei Drittel der Höhe
    bis zur Attika; die Mitteldurchfahrt ist ein Drittel breiter als die übrigen.
    """
    k = c["k"]
    o = []
    # Torhäuser mit Verbindungsmauern: kleine Tempelfronten, halb so hoch wie die Säulen
    for x in (-136, 102):
        wx = x + 34 if x < 0 else x - 16
        o.append(path(rect(wx, -28, 16, 28), fill=c["fac"]))
        o.append(path(f"M{wx + 5} 0V-16a3 3 0 0 1 6 0V0z", fill=c["glass"], stroke_width=".8"))
        o.append(path(f"M{wx - 1} -28h18", fill="none", stroke_width=".8"))
        o.append(path(rect(x, -38, 34, 38), fill=c["fac"]))
        o.append(path(rect(x + 3, -35, 28, 35), fill=c["glass"], stroke="none"))
        o.append(path("".join(rect(x + 3 + i * 8.2, -35, 3.4, 35) for i in range(4)), fill="#fff", stroke_width=".8"))
        o.append(path(rect(x - 2, -42, 38, 4.5), fill=c["fac"]))
        o.append(path(f"M{x - 3} -42L{x + 17} -52 {x + 37} -42z", fill=c["fac"]))
        o.append(path(f"M{x + 6} -43.5L{x + 17} -49.2 {x + 28} -43.5", fill="none", stroke_width=".7"))
    # Stufen
    o.append(path(rect(-92, -4, 184, 4), fill=c["fac"]))
    # Säulen: verjüngt, mit Echinus und Abakus, Schatten rechts
    cen = [-75, -46.5, -18, 18, 46.5, 75]
    top = -81
    shaft = "".join(f"M{n(x - 4.6)} -4L{n(x - 3.8)} {top}h7.6L{n(x + 4.6)} -4z" for x in cen)
    o.append(path(shaft, fill=c["fac"]))
    o.append(path("".join(f"M{n(x + 1.3)} -4L{n(x + 1.1)} {top}h2.7L{n(x + 4.6)} -4z" for x in cen), fill=f"url(#d{k})", stroke="none"))
    o.append(path("".join(f"M{n(x - 1.6)} -5L{n(x - 1.3)} {top + 1}" for x in cen), fill="none", stroke_width=".55"))
    o.append(path("".join(f"M{n(x - 3.8)} {top}l-1.4 -2.2h10.4l-1.4 2.2z" + rect(x - 5.6, top - 4.6, 11.2, 2.4) for x in cen), fill=c["fac"], stroke_width=".7"))
    # Gebälk: Architrav, Triglyphenfries, Kranzgesims
    ar = top - 4.6
    o.append(path(rect(-84, ar - 15, 168, 15), fill=c["fac"]))
    o.append(path(f"M-84 {n(ar - 6)}h168", fill="none", stroke_width=".8"))
    tri = cen + [-60.8, -32.2, -6, 6, 32.2, 60.8, -82, 82]
    o.append(path("".join(rect(x - 1.9, ar - 13.6, 3.8, 7) for x in tri), fill=c["glass"], stroke_width=".6"))
    o.append(path("".join(f"M{n(x - .6)} {n(ar - 13)}v6M{n(x + .6)} {n(ar - 13)}v6" for x in tri), fill="none", stroke_width=".45"))
    co = ar - 15
    o.append(path(rect(-88, co - 3.5, 176, 3.5), fill=c["fac"]))
    # Attika mit Relieffeld, darüber zwei Stufen für die Quadriga
    at = co - 3.5
    o.append(path(rect(-81, at - 12, 162, 12), fill=c["fac"]))
    o.append(path(rect(-52, at - 10, 104, 8), fill=c["glass"], stroke_width=".7"))
    o.append(path(rect(-50, at - 8.2, 100, 4.6), fill=f"url(#h{k})", stroke="none"))
    o.append(path(rect(-76, at - 9.5, 18, 7) + rect(58, at - 9.5, 18, 7), fill="none", stroke_width=".6"))
    o.append(path(rect(-83, at - 13.5, 166, 1.8), fill=c["fac"], stroke_width=".8"))
    st = at - 13.5
    o.append(path(rect(-56, st - 4, 112, 4), fill=c["fac"]))
    o.append(path(rect(-34, st - 7.5, 68, 3.5), fill=c["fac"]))
    o.append(place(quadriga(c), 0, st - 7.5, 1))
    return o


def quadriga(c):
    """Viergespann von vorn: vier Pferde dicht nebeneinander und leicht gefächert. Die
    inneren zeigen Brust und Kopf, die äußeren stehen schräg nach außen, sodass man ihren
    Leib und das angehobene Vorderbein sieht. Dahinter der Wagen und Viktoria mit
    ausgebreiteten Flügeln und dem Stab mit Kranz und Adler in der rechten Hand (vom
    Betrachter aus links). Ursprung unten Mitte.

    Bronze gegen den Himmel: eine dunkle Fläche; helle Haarlinien trennen die Pferde.
    """
    dk = c["dark"]
    lt = c["fac"]
    o = []
    # Viktoria hinter den Pferden
    vic = ("M-2 -12L-1.7 -23.6q1.7 -1.3 3.4 0L2 -12z"
           "M-1.7 -26.2a1.7 1.7 0 1 1 3.4 0a1.7 1.7 0 1 1 -3.4 0"
           "M-1.4 -23.2C-4.6 -23.8 -8.2 -26.8 -10 -32.4C-7 -31.2 -4 -29 -1.6 -25.4z"
           "M1.6 -25.4C4 -29 7 -31.2 10 -32.4C8.2 -26.8 4.6 -23.8 1.4 -23.2z")
    o.append(path(vic, fill=dk, stroke="none"))
    o.append(path("M-1.4 -22.6L-5 -26.2M-5.2 -15V-37.2M1.4 -22.4L3.8 -18", fill="none", stroke=dk, stroke_width="1"))
    o.append(circle(-5.2, -39, 1.8, fill="none", stroke=dk, stroke_width=".9"))
    o.append(path("M-5.2 -40.1v2.2M-6.3 -39h2.2M-7.3 -42q1 -1.4 2.1 -.5q1.1 -.9 2.1 .5", fill="none", stroke=dk, stroke_width=".65"))
    # Wagen zwischen den inneren Pferden
    o.append(path("M-5.6 -3V-10.4q5.6 -2.6 11.2 0V-3z", fill=dk, stroke=lt, stroke_width=".4"))

    def outer(s):
        """Äußeres Pferd, schräg nach außen gestellt (s = -1 links, 1 rechts)."""
        x = lambda v: n(s * v)
        body = (f"M{x(9.4)} -7.4C{x(9)} -10.6 {x(10.8)} -12.8 {x(13.6)} -13C{x(16.6)} -13.2 {x(19.4)} -12.6 {x(21.4)} -11.4"
                f"C{x(23)} -10.4 {x(23.2)} -8.2 {x(22.2)} -6.8C{x(19)} -6 {x(14)} -6 {x(9.4)} -7.4z")
        neck = (f"M{x(10)} -11.2C{x(9.8)} -14.6 {x(11.4)} -17.4 {x(13.8)} -19.6L{x(16.4)} -18.6"
                f"C{x(15)} -16.6 {x(14.4)} -14.4 {x(14.6)} -12.2z")
        head = (f"M{x(13.4)} -19.2L{x(13.2)} -21.6L{x(14.6)} -20.2C{x(16.4)} -19.8 {x(18.6)} -18 {x(19.6)} -16.4"
                f"Q{x(19.8)} -15.4 {x(18.8)} -15.2C{x(17.4)} -15.6 {x(15.8)} -16.6 {x(14.6)} -17.6z")
        legs = (f"M{x(11.2)} -7.4L{x(11)} 0M{x(13.6)} -7.6L{x(15.4)} -4.4L{x(14.4)} -2.4"
                f"M{x(20.4)} -7L{x(21)} -3.4L{x(20.4)} 0M{x(22.2)} -8.4q1 2.6 -.4 5.6")
        return [path(legs, fill="none", stroke=dk, stroke_width="1.2"),
                path(body + neck + head, fill=dk, stroke=lt, stroke_width=".4")]

    def inner(xc, s):
        """Inneres Pferd von vorn, Kopf leicht nach außen gewandt."""
        hx = xc + s * 1.1
        chest = (f"M{n(xc - 3.3)} -6.6C{n(xc - 3.9)} -9.6 {n(xc - 3.2)} -12.4 {n(xc - 1.6)} -13.4"
                 f"Q{n(xc)} -14 {n(xc + 1.6)} -13.4C{n(xc + 3.2)} -12.4 {n(xc + 3.9)} -9.6 {n(xc + 3.3)} -6.6"
                 f"Q{n(xc)} -5.4 {n(xc - 3.3)} -6.6z")
        neck = (f"M{n(xc - 2)} -12.4C{n(xc - 2)} -15 {n(hx - 1.8)} -17 {n(hx - 1.4)} -19.4"
                f"L{n(hx + 1.4)} -19.4C{n(hx + 1.9)} -17 {n(xc + 2.1)} -15 {n(xc + 2)} -12.4z")
        head = (f"M{n(hx - 1.4)} -20.6L{n(hx - 1.5)} -22.8L{n(hx - .5)} -21.3L{n(hx + .5)} -21.3L{n(hx + 1.5)} -22.8L{n(hx + 1.4)} -20.6"
                f"C{n(hx + 1.6)} -19 {n(hx + 1.3 + s * .6)} -17.2 {n(hx + .8 + s * .6)} -16Q{n(hx + s * .6)} -15.2 {n(hx - .8 + s * .6)} -16"
                f"C{n(hx - 1.3 + s * .6)} -17.2 {n(hx - 1.6)} -19 {n(hx - 1.4)} -20.6z")
        legs = (f"M{n(xc - 1.7 * s)} -7L{n(xc - 1.9 * s)} 0M{n(xc + 1.6 * s)} -7L{n(xc + 2.8 * s)} -4.4L{n(xc + 2 * s)} -2.4")
        return [path(legs, fill="none", stroke=dk, stroke_width="1.2"),
                path(chest + neck + head, fill=dk, stroke=lt, stroke_width=".4")]

    for s in (-1, 1):
        o += outer(s)
    for s in (-1, 1):
        o += inner(s * 5.2, s)
    # Zügel zum Wagen
    o.append(path("M-3.4 -9.8L-12.6 -14.6M3.4 -9.8L12.6 -14.6", fill="none", stroke=dk, stroke_width=".55"))
    return o


def berliner_dom(c):
    k = c["k"]
    o = []
    # Tambour und Hauptkuppel mit Laterne
    o.append(path(rect(-42, -100, 84, 32), fill=c["fac"]))
    o.append(path("".join(f"M{x} -76V-90a3 3 0 0 1 6 0V-76z" for x in range(-37, 34, 10)), fill=c["dark"], stroke="none"))
    o.append(path("M-46 -100a46 47 0 0 1 92 0z", fill=c["roof"]))
    o.append(path("M4 -146.8a46 47 0 0 1 42 46.8h-16q0 -32 -26 -46.8z", fill=f"url(#d{k})", stroke="none"))
    ribs = "M0 -147V-100" + "".join(f"M0 -147A{abs(x)} 47 0 0 {0 if x < 0 else 1} {x} -100" for x in (-33, -17, 17, 33))
    o.append(path(ribs, fill="none", stroke_width=".9"))
    o.append(path("M-48 -100h96", fill="none", stroke_width="1.8"))
    o.append(path(rect(-6.5, -160, 13, 14), fill=c["fac"]))
    o.append(path("M-2.5 -148v-8M2.5 -148v-8", fill="none", stroke_width="1"))
    o.append(path("M-8 -160a8 9 0 0 1 16 0z", fill=c["roof"]))
    o.append(path("M0 -169v-17M-4 -180h8", fill="none", stroke_width="1.3"))
    # Fassade mit großem Portalbogen
    o.append(path(rect(-62, -70, 124, 70), fill=c["fac"]))
    o.append(path("M-24 0V-40a24 24 0 0 1 48 0V0z", fill="#fff"))
    o.append(path("M-16 0V-38a16 16 0 0 1 32 0V0z", fill=c["dark"]))
    o.append(path("".join(rect(x, -64, 5, 64) for x in (-56, -45, -34, 29, 40, 51)), fill="#fff", stroke_width=".9"))
    o.append(path(rect(-64, -72, 128, 7), fill=c["fac"]))
    o.append(path("M-31 -72L0 -86 31 -72z", fill=c["fac"]))
    o.append(path("M-58 -72v-6M-46 -72v-6M46 -72v-6M58 -72v-6", fill="none", stroke_width="1.6"))
    # Ecktürme mit kleinen Kuppeln
    for x in (-90, 62):
        o.append(path(rect(x, -108, 28, 108), fill=c["fac"]))
        o.append(path(rect(x + 20, -108, 8, 108), fill=f"url(#d{k})", stroke="none"))
        o.append(path(f"M{x - 2} -108h32M{x - 1} -72h30", fill="none"))
        o.append(path(f"M{x + 9} -80V-97a5 5 0 0 1 10 0V-80zM{x + 9} -28V-50a5 5 0 0 1 10 0V-28z", fill=c["dark"]))
        o.append(path(rect(x + 4, -115, 20, 7), fill=c["fac"]))
        o.append(path(f"M{x + 3} -115a11 14 0 0 1 22 0z", fill=c["roof"]))
        o.append(path(rect(x + 11.5, -134, 5, 5.5), fill=c["fac"], stroke_width="1"))
        o.append(path(f"M{x + 14} -134v-13M{x + 11} -143h6", fill="none", stroke_width="1.1"))
    return o


def rotes_rathaus(c):
    """Rotes Rathaus: langer Backsteinbau mit drei Geschossen hoher Bogenfenster über einem
    Sockel, flachen Eckrisaliten und dem Turm über dem Mittelportal. Der Turm ist knapp
    dreimal so hoch wie die Fassade; oben Uhr, offene Bogengalerie, Ecktürmchen und Fahne.
    """
    k = c["k"]
    o = []
    bw, bh = 92, 48
    o.append(path(rect(-bw, -bh, 2 * bw, bh), fill=c["fac"]) + path(rect(-bw, -bh, 2 * bw, bh), fill=f"url(#h{k})", stroke="none"))
    xs = [x for x in range(-84, 85, 9) if abs(x) > 18 and abs(x) < 74]
    win = ""
    for y0, y1 in ((-18, -26), (-29, -37.5), (-40, -45)):
        win += "".join(f"M{x - 2.4} {y0}V{y1 + 2.4}a2.4 2.4 0 0 1 4.8 0V{y0}z" for x in xs)
    o.append(path(win, fill=c["glass"], stroke_width=".7"))
    o.append(path(f"M{-bw} -14h{2 * bw}M{-bw} -27.6h{2 * bw}M{-bw} -38.8h{2 * bw}", fill="none", stroke_width=".7"))
    o.append(path("".join(f"M{x - 2.6} 0V-7a2.6 2.6 0 0 1 5.2 0V0z" for x in xs), fill=c["dark"], stroke="none"))
    o.append(path(rect(-bw - 1.5, -bh - 3, 2 * bw + 3, 3), fill=c["fac"]))
    o.append(path("".join(rect(x - 1.2, -bh - 6, 2.4, 3) for x in range(-88, 89, 8)), fill=c["fac"], stroke_width=".6"))
    for x in (-bw, bw - 16):
        o.append(path(rect(x, -bh - 6, 16, bh + 6), fill=c["fac"]) + path(rect(x, -bh - 6, 16, bh + 6), fill=f"url(#h{k})", stroke="none"))
        o.append(path(f"M{x + 5} -18V-36a3 3 0 0 1 6 0V-18z", fill=c["glass"], stroke_width=".7"))
        o.append(path(rect(x - 1, -bh - 9, 18, 3), fill=c["fac"]))
    o.append(path(rect(bw - 6, -bh - 6, 6, bh + 6), fill=f"url(#d{k})", stroke="none"))
    # Turm
    tw = 13
    o.append(path(rect(-tw, -112, 2 * tw, 112), fill=c["fac"]) + path(rect(-tw, -112, 2 * tw, 112), fill=f"url(#h{k})", stroke="none"))
    o.append(path(rect(tw - 7, -112, 7, 112), fill=f"url(#d{k})", stroke="none"))
    o.append(path(f"M-5.5 0V-15a5.5 5.5 0 0 1 11 0V0zM-7.5 -56V-74a3 3 0 0 1 6 0V-56zM1.5 -56V-74a3 3 0 0 1 6 0V-56z", fill=c["dark"]))
    o.append(path(f"M{-tw - 1.5} -48h{2 * tw + 3}M{-tw - 1.5} -80h{2 * tw + 3}", fill="none", stroke_width=".9"))
    o.append(circle(0, -92, 6.5, fill="#fff"))
    o.append(path("M0 -92v-4.4M0 -92l3 1.8", fill="none", stroke_width=".9"))
    o.append(path(rect(-tw - 2, -105, 2 * tw + 4, 3), fill=c["fac"]))
    # offene Galerie mit Ecktürmchen
    o.append(path(rect(-10.5, -124, 21, 19), fill=c["fac"]))
    o.append(path("M-7.5 -108V-117a2 2 0 0 1 4 0V-108zM-2 -108V-117a2 2 0 0 1 4 0V-108zM3.5 -108V-117a2 2 0 0 1 4 0V-108z", fill=c["dark"], stroke="none"))
    o.append(path(f"M{-tw - 2} -105v-20l2.5 -5 2.5 5v20zM{tw - 3} -105v-20l2.5 -5 2.5 5v20z", fill=c["fac"]))
    o.append(path(rect(-11.5, -127, 23, 3), fill=c["fac"]))
    o.append(path("M0 -127v-22l9 3 -9 3", fill=c["fac"], stroke_width="1"))
    return o


def hochhaus(c, w=46, hgt=190, pat="g"):
    k = c["k"]
    o = [path(rect(-w / 2, -hgt, w, hgt), fill=c["fac"])]
    o.append(path(rect(-w / 2, -hgt, w - 9, hgt), fill=f"url(#{pat}{k})", stroke="none"))
    o.append(path(rect(w / 2 - 9, -hgt, 9, hgt), fill=f"url(#d{k})", stroke="none"))
    o.append(path(f"M{n(w / 2 - 9)} {n(-hgt)}V0", fill="none", stroke_width=".8"))
    o.append(path(f"M{n(-w / 2 + 6)} {n(-hgt)}v-8h{n(w * .4)}v8", fill=c["fac"]))
    return o


def kran(c):
    o = []
    o.append(path("M-3 0V-190h6V0M-3 -20l6 -14-6 -14 6 -14-6 -14 6 -14-6 -14 6 -14-6 -14 6 -14-6 -14 6 -14", fill="none", stroke_width="1"))
    o.append(path("M-42 -190h150v-5h-150zM0 -195l8 -20 40 20M8 -215l-40 20M100 -190v26", fill="none", stroke_width="1"))
    o.append(path(rect(-42, -190, 14, 12), fill=c["dark"], stroke="none"))
    return o


def oberbaumbruecke(c, span=420):
    k = c["k"]
    o = []
    x0 = -span / 2
    arches = 7
    aw = span / arches
    # Pfeiler und Bögen über dem Wasser
    o.append(path(rect(x0, -40, span, 40), fill=c["fac"]) + path(rect(x0, -40, span, 40), fill=f"url(#h{k})", stroke="none"))
    holes = "".join(f"M{n(x0 + i * aw + 6)} 1V-14a{n((aw - 12) / 2)} 16 0 0 1 {n(aw - 12)} 0V1z" for i in range(arches))
    o.append(path(holes, fill=PAPER))
    # Hochbahn-Arkade
    o.append(path(rect(x0, -68, span, 28), fill=c["fac"]))
    ar = "".join(f"M{n(x)} -42V-56a4.5 4.5 0 0 1 9 0V-42z" for x in frange(x0 + 8, -x0 - 12, 15))
    o.append(path(ar, fill=c["dark"], stroke="none"))
    zin = "".join(rect(x, -73, 6, 5) for x in frange(x0 + 2, -x0 - 6, 12))
    o.append(path(zin, fill=c["fac"], stroke_width=".9"))
    o.append(path(f"M{n(x0 - 4)} -40H{n(-x0 + 4)}M{n(x0 - 2)} -68H{n(-x0 + 2)}", fill="none", stroke_width="1.6"))
    # U-Bahn auf der Hochbahn
    tr = ""
    for i in range(4):
        tx = x0 + 62 + i * 47
        if -44 < tx < 40 or -44 < tx + 44 < 40:
            continue
        o.append(path(f"M{n(tx)} -73v-10q0 -2.5 2.5 -2.5h39q2.5 0 2.5 2.5v10z", fill=c["roof"]))
        tr += "".join(rect(tx + 4 + j * 9, -82, 6, 5) for j in range(4))
    o.append(path(tr, fill="#fff", stroke_width=".7"))
    # Türme mit Zinnenkranz und Spitzhelm
    for x in (-34, 14):
        o.append(path(rect(x, -120, 20, 120), fill=c["fac"]) + path(rect(x, -120, 20, 120), fill=f"url(#h{k})", stroke="none"))
        o.append(path(rect(x + 14, -120, 6, 120), fill=f"url(#d{k})", stroke="none"))
        o.append(path(f"M{x + 1} -132L{x + 10} -174 {x + 19} -132z", fill=c["roof"]))
        o.append(path(f"M{x + 10} -174L{x + 19} -132h-6z", fill=f"url(#d{k})", stroke="none"))
        o.append(path("".join(rect(x - 3 + i * 5.7, -132, 3.2, 4.5) for i in range(5)), fill=c["fac"], stroke_width=".9"))
        o.append(path(rect(x - 3, -128, 26, 8), fill=c["fac"]))
        o.append(path(f"M{x + 10} -174v-11", fill="none"))
        o.append(path(f"M{x + 6} -92V-106a4 4 0 0 1 8 0V-92z", fill=c["dark"]))
        o.append(path(f"M{x + 3} 0V-30a7 7 0 0 1 14 0V0z", fill=PAPER))
    return o


# ---------------------------------------------------------------------------
# Kleinteile
# ---------------------------------------------------------------------------

def cloud(x, y, w, rng):
    """Wolke wie im Stich: oben eine offene Bogenlinie, unten waagerechte Schraffur.

    (x, y) ist die linke untere Ecke, w die Breite.
    """
    lumps = 4 if w < 140 else 5
    cs = []
    for i in range(lumps):
        t = (i + .5) / lumps
        r = w * (.105 + .1 * math.sin(math.pi * t)) * rng.uniform(.9, 1.12)
        cx = x + w * (.13 + .74 * t) + rng.uniform(-.02, .02) * w
        cs.append((cx, y - r * rng.uniform(.1, .5) - w * .05 * math.sin(math.pi * t), r))

    def top(px):
        best = None
        for i, (cx, cy, r) in enumerate(cs):
            if abs(px - cx) < r:
                v = cy - math.sqrt(r * r - (px - cx) ** 2)
                if best is None or v < best[0]:
                    best = (v, i)
        return best

    # Bogenlinie: je sichtbarem Kreisstück ein Bogen
    segs, cur = [], None
    px = x
    while px <= x + w:
        b = top(px)
        if b is None or b[0] > y - 5:
            cur = None
        elif cur is None or cur[0] != b[1]:
            cur = [b[1], (px, b[0]), (px, b[0])]
            segs.append(cur)
        else:
            cur[2] = (px, b[0])
        px += .5
    d, last = "", None
    for ci, p0, p1 in segs:
        if p1[0] - p0[0] < 2:
            continue
        r = cs[ci][2]
        d += ("L" if last is not None and p0[0] - last < 1.2 else "M") + f"{n(p0[0])} {n(p0[1])}A{n(r)} {n(r)} 0 0 1 {n(p1[0])} {n(p1[1])}"
        last = p1[0]
    out = path(d, fill="none", stroke_width="1.1")
    # Schraffur: unten rechts dichter, nach oben kürzer
    hd = ""
    hgt = y - min(cy - r for cx, cy, r in cs)
    k = 0
    while True:
        yy = y - 1.5 - k * 3.6
        if y - yy > hgt * .62:
            break
        xl = min((cx - math.sqrt(r * r - (yy - cy) ** 2) for cx, cy, r in cs if abs(yy - cy) < r), default=None)
        xr = max((cx + math.sqrt(r * r - (yy - cy) ** 2) for cx, cy, r in cs if abs(yy - cy) < r), default=None)
        if xl is None:
            break
        xl, xr = max(xl, x), min(xr, x + w)
        xa = xl + (xr - xl) * (.3 + .09 * k) + rng.uniform(-4, 4)
        xb = xr - 3 - rng.uniform(0, 7) - k * 1.5
        if xb - xa < 9:
            break
        if xb - xa > 34 and rng.random() < .5:
            g = xa + (xb - xa) * rng.uniform(.3, .7)
            hd += f"M{n(xa)} {n(yy)}H{n(g - 3)}M{n(g + 3)} {n(yy)}H{n(xb)}"
        else:
            hd += f"M{n(xa)} {n(yy)}H{n(xb)}"
        k += 1
    hd += f"M{n(x + w * .08)} {n(y + 2.4)}H{n(x + w * .52)}M{n(x + w * .58)} {n(y + 2.4)}H{n(x + w * .93)}M{n(x + w * .3)} {n(y + 6.4)}H{n(x + w * .78)}M{n(x + w * .5)} {n(y + 10.4)}H{n(x + w * .7)}"
    return out + path(hd, fill="none", stroke_width=".8")


def lamp(x, y):
    return (f'<path d="M{n(x)} {n(y)}v-56M{n(x - 2.5)} {n(y)}h5M{n(x - 2)} {n(y - 12)}h4" fill="none" stroke-width="1.6"/>'
            f'<path d="M{n(x - 5)} {n(y - 56)}h10l-2.5 -11h-5zM{n(x - 6)} {n(y - 67)}h12l-6 -6z" fill="#fff"/>')


def litfass(x, y, c):
    return (path(rect(x - 8, y - 32, 16, 32), fill="#fff") + path(rect(x + 4, y - 32, 4, 32), fill=f"url(#d{c['k']})", stroke="none")
            + path(f"M{n(x - 10)} {n(y - 32)}h20l-3 -5h-14zM{n(x - 5)} {n(y - 37)}q5 -9 10 0", fill=c["roof"])
            + path(rect(x - 6, y - 28, 5, 9) + rect(x + 1, y - 26, 5, 12) + rect(x - 6, y - 16, 6, 10), fill=c["glass"], stroke_width=".7"))


def person(x, y, c, s=1.0, v=0, flip=False):
    """Fußgänger, etwa sieben Kopfhöhen groß. Ursprung Fußpunkt.

    v: 0 Mann im Mantel, gehend; 1 stehend mit Tasche; 2 Frau im Rock, gehend; 3 mit Hund.
    Dunkle Figur mit hellem Saum, damit sie auch vor dunklen Türen lesbar bleibt.
    """
    dk = c["dark"]
    if v == 1:
        body = "M-1.6 -21.2C-3 -20.8 -3.4 -19 -3.3 -16.4L-3.5 -6.8H3.3L3.1 -16.4C3.2 -19 2.8 -20.8 1.5 -21.2z"
        legs = "M-1.2 -7V-.2M1.1 -7V-.2"
        extra = "M3.2 -18.6L3.9 -12.4"
        bag = rect(3.2, -12.8, 3.4, 4.2)
    elif v == 2:
        body = "M-1.4 -21.2C-2.6 -20.8 -2.9 -19 -2.7 -16.6L-2 -14.6L-4.2 -8.4H3.8L1.8 -14.6L2.5 -16.6C2.7 -19 2.4 -20.8 1.3 -21.2z"
        legs = "M-1 -8.4L-2.6 -.2M1 -8.4L2.4 -.2"
        extra = "M2.4 -18.6L4 -13.4"
        bag = ""
    else:
        body = "M-1.6 -21.2C-3 -20.8 -3.4 -19 -3.3 -16.4L-3.8 -9.6H3.2L3 -16.4C3.1 -19 2.8 -20.8 1.5 -21.2z"
        legs = "M-1 -9.6L-3.4 -.2M1.1 -9.6L3.2 -.2"
        extra = "M2.8 -18.8L4.6 -12.6" if v == 0 else "M2.8 -18.6L5.6 -13.4L11 -6.4"
        bag = ""
    head = "M-1.75 -23.4a1.75 1.95 0 1 0 3.5 0a1.75 1.95 0 1 0 -3.5 0"
    inner = [path(legs + extra, fill="none", stroke=dk, stroke_width="1.35"),
             path(body + head + bag, fill=dk, stroke="#fff", stroke_width=".55")]
    if v == 3:
        dog = "M8.6 -5.4q3.6 -1.2 7 0l1.4 -2.2 1.4 .6 -.6 2.4q-.4 1 -1.6 1.4v3h-1.2l-.4 -2.6h-4.4l-.6 2.6h-1.2v-3q-1.4 -.6 -1.6 -2.2z"
        inner.append(path(dog, fill=dk, stroke="#fff", stroke_width=".45"))
        inner.append(path("M8.8 -5.4q-1.4 -1 -1.8 -3", fill="none", stroke=dk, stroke_width=".9"))
    return place(inner, x, y, s, flip)


def cyclist(x, y, c, flip=False):
    """Radfahrer von der Seite. Ursprung: Aufstandspunkt des Hinterrads."""
    inner = [circle(0, -6.5, 6.5, fill="none", stroke_width="1.2") + circle(18, -6.5, 6.5, fill="none", stroke_width="1.2"),
             path("M0 -6.5L6 -16.5L15 -17L7.5 -6.5zM6 -16.5L7.5 -6.5M15.4 -19.6L18 -6.5M13.2 -20.2h3.6M4 -17.4h4", fill="none", stroke_width="1.1"),
             path("M6.2 -18.4L10.6 -26.6", fill="none", stroke=c["dark"], stroke_width="4.2"),
             path("M6.4 -18L10.6 -12.4L8.4 -5.6M10.6 -26L15.4 -20.2", fill="none", stroke=c["dark"], stroke_width="1.9"),
             circle(12, -30.2, 2.5, fill=c["dark"], stroke="none")]
    return place(inner, x, y, 1, flip)


def car(x, y, c, flip=False, kind=0):
    if kind == 1:    # Kombi
        d = "M0 0v-7q0 -2.2 3 -2.6l5 -1q5.5 -6.4 12.5 -6.4h20q3.5 0 4.5 3l2.5 7q1.5 1 1.5 3.5v3.5z"
        wn = "M11 -10.6q4 -4.4 9 -4.4h2.5v4.4zM25 -15h7.5v4.4h-7.5zM35 -15h5q2 0 2.6 1.6l1 2.8h-8.6z"
        wheels = (11, 39)
    elif kind == 2:  # Lieferwagen
        d = "M0 0v-9q0 -2 2.4 -2.6l5.6 -1.4 4.4 -8.4q1 -1.6 3.4 -1.6h33q3 0 3 3v20z"
        wn = "M10.4 -13l3.6 -7h6v7z"
        wheels = (11, 41)
    else:
        d = "M0 0v-7q0 -2 3 -2.4l5 -1.1q6 -6.5 13 -6.5h9q7 0 12 6.5l7 1.5q3 .6 3 3v6z"
        wn = "M11 -10.5q4 -4.5 9 -4.5h2v4.5zM24.5 -15h5q5 0 9 4.5h-14z"
        wheels = (11, 40)
    if kind == 2:    # der Lieferwagen ist nach links gezeichnet
        x, flip = (x - 54, False) if flip else (x + 54, True)
    inner = [path(d, fill="#fff"), path(wn, fill=c["glass"], stroke_width=".8"),
             path("M1 -5h3M23.4 -10.5V-1" if kind != 2 else "M1 -5h3M22.4 -13V-1M22.4 -13h29", fill="none", stroke_width=".8")]
    for wx in wheels:
        inner.append(circle(wx, 0, 4.4, fill=c["dark"]) + circle(wx, 0, 1.4, fill="#fff", stroke="none"))
    return place(inner, x, y - 4.4, 1, flip)


def bus(x, y, c, flip=False):
    """Doppeldecker von der Seite."""
    inner = [path("M0 0v-35q0 -4 4 -4h82q4 0 4 4v35z", fill="#fff"),
             path("".join(rect(5 + i * 12, -35, 9.5, 9) for i in range(7)) + "".join(rect(5 + i * 12, -20, 9.5, 9) for i in range(5)) + rect(66, -20, 9, 18) + rect(78, -20, 8, 9), fill=c["glass"], stroke_width=".8"),
             path("M0 -23.5h90M0 -7h64M70.5 -20v18", fill="none", stroke_width="1")]
    for wx in (17, 52):
        inner.append(circle(wx, 0, 5, fill=c["dark"]) + circle(wx, 0, 1.6, fill="#fff", stroke="none"))
    return place(inner, x, y - 5, 1, flip)


def boat(x, y, c, s=1.0):
    """Ausflugsschiff. Ursprung Wasserlinie Mitte."""
    inner = [path("M-60 -9h120l-11 9h-98z", fill="#fff"), path(rect(-42, -20, 76, 11), fill="#fff"),
             path("".join(rect(-38 + i * 10, -17.5, 7, 6) for i in range(7)), fill=c["glass"], stroke_width=".7"),
             path("M-46 -20h84M-22 -20v-8h32v8M-50 -9v-6h8M42 -9v-17l9 3-9 3M-58 -4.5h113", fill="none"),
             path("M-52 3.5h34M-10 3.5h42M-34 7.5h50", fill="none", stroke_width=".9")]
    return place(inner, x, y, s)


def car_front(c):
    return [path("M-11 0v-9q0 -3 3 -3.4l2.4 -6.2q.8 -2 3 -2h5.2q2.2 0 3 2l2.4 6.2q3 .4 3 3.4v9z", fill="#fff"),
            path("M-5.6 -13l1.7 -4.6h7.8l1.7 4.6z", fill=c["glass"], stroke_width=".8"),
            path("M-11 0h5v3h-5zM6 0h5v3h-5z", fill=c["dark"], stroke="none"),
            path("M-8.5 -7.5h3.4M5.1 -7.5h3.4", fill="none", stroke_width="1.6")]


def bus_front(c):
    return [path("M-12 0v-37q0 -3 3 -3h18q3 0 3 3v37z", fill="#fff"),
            path(rect(-9.5, -36, 19, 9) + rect(-9.5, -22, 19, 11), fill=c["glass"], stroke_width=".8"),
            path("M-12 -24.5h24M-9 -5h4M5 -5h4", fill="none"),
            path("M-11 0h5v3h-5zM6 0h5v3h-5z", fill=c["dark"], stroke="none")]


# ---------------------------------------------------------------------------
# Aufbau
# ---------------------------------------------------------------------------

def row(rng, c, x0, x1, base, scale, maker, wr, gaps=(), jitter=10):
    """Eine Häuserreihe von x0 bis x1 (kein Haus ragt über x1); gibt SVG-Teile zurück."""
    out, x = [], x0
    while x < x1:
        w = rng.uniform(*wr)
        if x + w * scale > x1:
            break
        skip = any(a < x + w * scale / 2 < b for a, b in gaps)
        if not skip:
            parts, _h = maker(w, rng, c)
            y = base + rng.uniform(-jitter, 0)
            out.append(place(parts, x, y, scale))
        x += w * scale + (rng.uniform(4, 26) * scale if rng.random() < .22 else 0)
    return out


def trees_band(rng, c, x0, x1, base, s0, s1, density, wave=0.0, poplars=.08, mass=0.0, kinds=None):
    """Baumreihe; weiter unten stehende Bäume liegen vorn.

    mass > 0 legt vor die Stämme ein geschlossenes Laubdach (Höhe als Anteil einer
    mittleren Baumhöhe), sodass nur die Kronen herausragen: ein Wald statt einzelner
    Kugelbäume. Die Kronen sind dann unterschiedlich breit und flach.
    """
    x = x0
    items = []
    while x < x1:
        s = rng.uniform(s0, s1)
        y = base + rng.uniform(-8, 8) + wave * math.sin(x / 90)
        kind = POPLAR if rng.random() < poplars else (rng.choice(kinds) if kinds else None)
        sy = s * rng.uniform(.74, .96) if mass else None
        items.append((y, tree(x, y, s, rng, kind, sy=sy)))
        x += rng.uniform(.5, 1.1) * 70 * s / density
    items.sort(key=lambda t: t[0])
    out = [t for _, t in items]
    if mass:
        sm = (s0 + s1) / 2
        top = base - mass * 110 * sm
        d, lit, shade = f"M{n(x0 - 6)} {n(base + 10)}", "", ""
        xx = x0 - 6
        d += f"L{n(xx)} {n(top + 8)}"
        while xx < x1 + 6:
            r = rng.uniform(9, 17) * sm / .5
            yb = top + rng.uniform(-5, 5) * sm / .5 + wave * math.sin(xx / 90)
            d += f"A{n(r)} {n(r * .8)} 0 0 1 {n(xx + 2 * r)} {n(yb)}"
            lit += f"M{n(xx + r * .35)} {n(yb - r * .25)}q{n(r * .4)} {n(-r * .5)} {n(r * .9)} {n(-r * .42)}"
            shade += crescent(xx + r, yb + r * .55, r * .9)
            xx += 2 * r * rng.uniform(.8, 1)
        d += f"L{n(xx)} {n(base + 10)}z"
        out.append(path(d, stroke="none") + path(shade, fill="currentColor", stroke="none") + path(lit, fill="none", stroke_width="1.1"))
    return leaves(c, out)


def house_row(rng, c, x0, x1, base, scale, roofs, floors=None):
    """Vordere Reihe: füllt x0 bis x1 lückenlos. floors legt die Geschosszahl je Haus fest."""
    widths = []
    total = 0
    while total < (x1 - x0) / scale - 70:
        w = rng.uniform(108, 172)
        widths.append(w)
        total += w
    f = (x1 - x0) / scale / total
    out, x = [], x0
    for i, w in enumerate(widths):
        w *= f
        nf = floors[i % len(floors)] if floors else None
        parts, _h = front_house(w, rng, c, roofs[i % len(roofs)], nf)
        out.append(place(parts, x, base, scale))
        x += w * scale
    return out


def water(rng, bank, face):
    """Wellenlinien der Spree: nach vorn länger, weiter und kräftiger."""
    ds = ["", "", ""]
    y = 527.0
    while y < 726:
        t = (y - 527) / (H - 527)
        x = bank(y) + face(y) + 6 + rng.uniform(0, 46)
        while x < W:
            ln = rng.uniform(20, 56) * (1 + 1.3 * t)
            amp = 2 + 2 * t
            ds[0 if t < .3 else 1 if t < .62 else 2] += f"M{n(x)} {n(y)}q{n(ln / 4)} {n(-amp)} {n(ln / 2)} 0t{n(ln / 2)} 0"
            x += ln + rng.uniform(14, 56) * (1 + 1.5 * t)
        y += 6.6 + 7 * t
    return (path(ds[0], fill="none", stroke=B["ink"], stroke_width=".9") + path(ds[1], fill="none", stroke=MID, stroke_width="1.05")
            + path(ds[2], fill="none", stroke=M["ink"], stroke_width="1.25"))


def build():
    def R(tag):
        """Eigene Zufallsfolge je Bildteil: Änderungen an einem Teil verschieben die anderen nicht."""
        return random.Random(f"{SEED}/{tag}")

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" stroke-linejoin="round" stroke-linecap="round">',
         defs()]
    SW = G - 14          # Gehweg-Oberkante: hier stehen die vorderen Häuser
    AX = 1200            # Achse des Boulevards
    VY = 574             # Fluchtpunkt = Fuß des Tors
    GAP = (972, 1428)    # Öffnung der vorderen Reihe
    QUAY = 1962

    def bank(y):
        """Linkes Spreeufer (Oberkante der Ufermauer): läuft nach hinten leicht nach rechts."""
        return QUAY + 28 + (SW - 9 - y) * .07

    def face(y):
        """Sichtbare Breite der Mauerfläche zum Wasser: vorn breiter als hinten."""
        return 3 + 22 * ((y - 516) / (H - 516)) ** 1.3

    # Himmel: wenige Wolken, zwei kleine Vogelzüge
    rng = R("himmel")
    sky = [cloud(286, 124, 150, rng), cloud(742, 86, 118, rng), cloud(1118, 168, 96, rng), cloud(1404, 78, 132, rng),
           cloud(2070, 152, 140, rng), cloud(2246, 262, 92, rng), cloud(26, 236, 84, rng)]
    birds = "".join(f"M{n(x)} {n(y)}q4 -5 8 0q4 -5 8 0" for x, y in ((640, 206), (668, 194), (690, 212), (1640, 96), (1668, 110), (1016, 228)))
    sky.append(path(birds, fill="none", stroke_width="1.1"))
    o.append(group(sky, stroke=SKY, fill="none"))

    # Wahrzeichen am Horizont, von West nach Ost
    lm = []
    lm.append(place(funkturm(L), 214, 396, .94))
    lm.append(place(hochhaus(L, 40, 118, "h"), 380, 386, 1))
    lm.append(place(gedaechtniskirche(L), 580, 398, 1.3))
    lm.append(place(siegessaeule(L), 866, 452, 1.14))
    lm.append(place(reichstag(L), 1492, 432, .94))
    lm.append(place(hochhaus(L, 48, 200), 1902, 396, 1))
    lm.append(place(hochhaus(L, 34, 118), 1946, 396, 1))
    lm.append(place(berliner_dom(L), 1724, 404, 1.0))
    lm.append(place(fernsehturm(L), 1846, 404, .76))
    lm.append(place(rotes_rathaus(L), 2058, 447, 1.0))
    o.append(group(lm, stroke=L["ink"], stroke_width="1.3", fill="none"))
    o.append(group([place(kran(B), 1004, 430, .66)], stroke=B["ink"], stroke_width="1.3", fill="none"))

    # Spree, fernes Ufer und Oberbaumbrücke (rechts)
    o.append(trees_band(R("ufer-fern"), dict(leaf=FAR, hi="#d3e0d6", sh="#9ab5a5"), 2160, 2420, 470, .26, .38, 1.2, poplars=.22))
    o.append(water(R("wasser"), bank, face))
    o.append(group([place(oberbaumbruecke(M, 430), 2196, 520, 1.0)], stroke=M["ink"], stroke_width="1.3", fill="none"))
    refl = "".join(f"M{n(x)} {n(524 + j * 5)}h{n(13 - j * 3)}" for x in (2162, 2210) for j in range(3))
    o.append(path(refl, fill="none", stroke=M["ink"], stroke_width="1"))
    o.append(group([boat(2296, 556, M, .52)], stroke=M["ink"], stroke_width="1.6", fill="none"))

    # Hintere Dächerreihe. Frei bleiben der Tiergarten und die Plätze vor Kirche und Dom.
    tier = (742, 1826)
    back = row(R("reihe-hinten"), B, -20, 1980, 408, .5, mid_house, (70, 130), gaps=[(150, 282), tier, (420, 680)], jitter=12)
    o.append(group(back, stroke=B["ink"], stroke_width="1.6", fill="none"))
    o.append(trees_band(R("baeume-hinten-west"), B, -10, 150, 432, .34, .48, .9, poplars=.12, mass=.32))
    o.append(trees_band(R("baeume-funkturm"), B, 150, 280, 434, .22, .3, 1.5, poplars=.0))
    o.append(trees_band(R("baeume-hinten-west2"), B, 280, 420, 432, .34, .48, .9, poplars=.12, mass=.32))
    o.append(trees_band(R("baeume-kirche"), B, 420, 680, 430, .24, .32, 1.6, poplars=.0))        # vor der Gedächtniskirche
    o.append(trees_band(R("baeume-hinten-mitte"), B, 680, 750, 432, .34, .48, .9, poplars=.12, mass=.32))
    o.append(trees_band(R("lustgarten"), B, 1616, 1836, 426, .32, .44, 1.4, poplars=.0, mass=.32))      # Lustgarten vor dem Dom
    o.append(trees_band(R("baeume-hinten-ost"), B, 1836, 1975, 432, .32, .46, 1.0, poplars=.12, mass=.32))
    # Tiergarten: Baumkronen in Staffeln
    o.append(trees_band(R("tiergarten-hinten"), B, tier[0], 1650, 486, .46, .66, 1.5, wave=5, mass=.42, kinds=[0, 2, 2, 4, 1]))
    o.append(trees_band(R("tiergarten-vorn"), B, tier[0] + 20, 1640, 516, .5, .7, 1.2, wave=4, poplars=.03, mass=.36, kinds=[0, 2, 2, 4, 1]))

    # Mittlere Reihe und Ufermauer
    mid = row(R("reihe-mitte"), M, -30, 1992, 536, .72, mid_house, (72, 128), gaps=[(770, 1640)], jitter=14)
    o.append(group(mid, stroke=M["ink"], stroke_width="1.4", fill="none"))
    o.append(trees_band(R("baeume-mitte-west"), M, -10, 760, 552, .56, .8, .8, poplars=.08, mass=.3))
    o.append(trees_band(R("baeume-mitte"), M, 760, 1650, 566, .58, .84, 1.25, wave=5, poplars=.03, mass=.16))
    o.append(trees_band(R("baeume-mitte-ost"), M, 1650, 1900, 552, .56, .8, .8, poplars=.08, mass=.3))

    # Platz vor dem Tor: Pflaster in Flucht, zwei Rasenstücke mit Brunnen
    rw0, rw1 = 150, 15

    def py(f):
        return VY + (SW - VY) * f
    plaza = [path(f"M{GAP[0] - 4} {SW + 1}V{VY - 2}H{GAP[1] + 4}V{SW + 1}z", fill=PAPER, stroke="none")]
    rays = "".join(f"M{n(AX + dx * .1)} {VY + 3}L{n(AX + dx)} {SW}" for dx in (-470, -390, -310, -240, 240, 310, 390, 470))
    rays += "".join(f"M{GAP[0]} {n(py(f))}H{GAP[1]}" for f in (.1, .17, .26, .38, .54, .75))
    plaza.append(path(rays, fill="none", stroke=B["hi"], stroke_width="1"))
    plaza.append(path(f"M{AX - rw0 - 26} {SW}L{AX - rw1 - 3} {VY}h{2 * rw1 + 6}L{AX + rw0 + 26} {SW}z", fill=PAPER, stroke="none"))
    # Rasenstücke mit Brunnen zu beiden Seiten, zwischen Tor und den ersten Linden
    for side in (-1, 1):
        cx, cy = AX + side * 150, py(.24)
        plaza.append(ellipse(cx, cy, 44, 6.4, fill=LAWN, stroke=M["ink"], stroke_width="1"))
        plaza.append(ellipse(cx, cy - 1.6, 33, 3.6, fill="none", stroke=M["hi"], stroke_width=".8"))
        plaza.append(ellipse(cx, cy, 10, 2.2, fill="#fff", stroke=M["ink"], stroke_width=".9"))
        plaza.append(path(f"M{n(cx)} {n(cy)}v-8M{n(cx - .8)} {n(cy - 7.4)}q-3.6 -2.4 -5.2 4.6M{n(cx + .8)} {n(cy - 7.4)}q3.6 -2.4 5.2 4.6", fill="none", stroke=M["ink"], stroke_width=".75"))
    o.append(group(plaza))
    hedge = f"M{GAP[0]} {VY}v-6" + "q4 -3.4 8 0" * ((GAP[1] - GAP[0]) // 8) + "v6z"
    o.append(path(hedge, fill=M["leaf"], stroke="none"))
    o.append(group([place(brandenburger_tor(M), AX, VY, 1.3)], stroke=M["ink"], stroke_width="1.05", fill="none"))
    # Fahrbahn
    road = [path(f"M{AX - rw0} {SW}L{AX - rw1} {VY}M{AX + rw0} {SW}L{AX + rw1} {VY}", fill="none", stroke_width="1.5"),
            path(f"M{AX - rw0 - 26} {SW}L{AX - rw1 - 3} {VY}M{AX + rw0 + 26} {SW}L{AX + rw1 + 3} {VY}", fill="none", stroke_width=".9", stroke=M["ink"])]
    dash = ""
    for i in range(12):
        f0, f1 = 1 / (1 + i * .42), 1 / (1 + (i + .45) * .42)
        dash += f"M{AX} {n(py(f0))}V{n(py(f1))}"
    road.append(path(dash, fill="none", stroke_width="1.1", stroke=M["ink"]))

    def rx(u, f):
        """x auf der Fahrbahn: u von -150 bis 150 quer, f in der Tiefe."""
        return AX + u * (rw1 + (rw0 - rw1) * f) / rw0
    lanes = ""
    for i in range(9):
        f0, f1 = 1 / (1 + (i + .1) * .5), 1 / (1 + (i + .5) * .5)
        if f0 > .86:
            continue
        lanes += "".join(f"M{n(rx(u, f0))} {n(py(f0))}L{n(rx(u, f1))} {n(py(f1))}" for u in (-75, 75))
    road.append(path(lanes, fill="none", stroke_width=".9", stroke=M["hi"]))
    zebra = "".join(f"M{n(rx(u, .9))} {n(py(.9))}L{n(rx(u + 12, .9))} {n(py(.9))}L{n(rx(u + 12, .975))} {n(py(.975))}L{n(rx(u, .975))} {n(py(.975))}z" for u in range(-138, 130, 24))
    road.append(path(zebra, fill=B["roof"], stroke="none"))
    o.append(group(road, stroke=F["ink"]))
    # Fußgänger auf dem Platz, hinten klein
    folk = []
    for dx, f, v in ((-300, .5, 0), (-286, .5, 1), (330, .62, 2), (-410, .8, 3), (330, .36, 0), (344, .36, 2), (-250, .4, 2),
                     (420, .86, 0), (436, .86, 1), (-100, .1, 0), (92, .1, 1), (-330, .14, 2), (250, .12, 0)):
        folk.append(person(AX + dx * (.42 + .58 * f), py(f), M if f < .45 else F, .3 + .62 * f, v, flip=dx > 0))
    o.append(group(folk))
    veh = []
    for u, f, kind in ((-36, .2, "car"), (38, .3, "bus"), (-110, .48, "car"), (38, .74, "car")):
        parts = bus_front(F) if kind == "bus" else car_front(F)
        veh.append(place(parts, rx(u, f), py(f), 1.5 * f))
    o.append(group(veh, stroke=F["ink"], stroke_width="1.2", fill="none"))
    # Linden in Flucht, hinten zuerst; das vorderste Paar steht vor den Hausecken
    rng = R("linden")
    lind, near = [], []
    for i in range(2, -1, -1):
        f = 1 / (1 + i * .4)
        y = VY + (SW - 4 - VY) * f
        for side in (-1, 1):
            t = tree(AX + side * (rw0 + 52) * f, y, .92 * f, rng, (i * 2 + (side > 0)) % 5, LIND[i])
            (near if i == 0 else lind).append(t)
    o.append(group(lind))

    # Vordere Häuserreihe, links und rechts des Boulevards
    roofs = ["mansard", "gable", "mansard", "steep", "tower", "mansard", "gable", "steep", "mansard", "tower"]
    # Traufhöhen wechseln: dazwischen ein älteres, niedrigeres Haus, damit die Reihe atmet
    front = (house_row(R("vorn-links"), F, -46, GAP[0], SW, .86, roofs, floors=[5, 4, 5, 3, 5, 4, 5, 5])
             + house_row(R("vorn-rechts"), F, GAP[1], QUAY - 2, SW, .86, roofs[3:] + roofs[:3], floors=[4, 5, 3, 5, 4]))
    o.append(group(front, stroke=F["ink"], stroke_width="1.45", fill="none"))
    o.append(group(near))

    # Ufer vorn und Schiff
    o.append(group([boat(2150, 618, F, .9)], stroke=F["ink"], stroke_width="1.4", fill="none"))
    # Ufermauer bis zur Querstraße: oben die Uferpromenade, rechts die Mauerfläche zum Wasser
    # mit Steinlagen, die in die Tiefe laufen.
    yb = SW - 2
    ys = [516 + (yb - 516) * i / 16 for i in range(17)]
    top = " ".join(f"{n(bank(y))} {n(y)}" for y in ys)
    foot = " ".join(f"{n(bank(y) + face(y))} {n(y)}" for y in reversed(ys))
    o.append(path(f"M{n(bank(516) - 7)} 516L{n(bank(yb) - 7)} {yb}H{n(bank(yb))}L{n(bank(516))} 516z", fill="#fff", stroke="none"))
    o.append(path(f"M{top}L{foot}z", fill="#fff", stroke=M["ink"], stroke_width="1.1"))
    courses = "".join("M" + " L".join(f"{n(bank(y) + face(y) * fr)} {n(y)}" for y in ys[5:]) for fr in (.34, .68))
    o.append(path(courses, fill="none", stroke=M["ink"], stroke_width=".6"))
    o.append(path(f"M{n(bank(516) - 7)} 516L{n(bank(yb) - 7)} {yb}", fill="none", stroke=M["ink"], stroke_width=".8"))
    # Die Querstraße führt auf einer Brücke über die Spree: Brüstung an der hinteren
    # Gehwegkante, Pfeiler mit Deckplatten, am Brückenkopf eine Laterne.
    bx0 = bank(SW) - 8
    o.append(path(rect(bx0, SW - 15, W + 8 - bx0, 15), fill="#fff", stroke="none"))
    o.append(path(rect(bx0, SW - 12, W + 8 - bx0, 10), fill="url(#vF)", stroke="none"))
    piers = [bx0] + [x for x in frange(bx0 + 96, W + 40, 104)]
    o.append(path("".join(rect(x, SW - 18, 12, 18) for x in piers), fill="#fff", stroke=F["ink"], stroke_width="1.3"))
    o.append(path("".join(rect(x - 2, SW - 21, 16, 3) for x in piers), fill="#fff", stroke=F["ink"], stroke_width="1.2"))
    o.append(path(f"M{n(bx0)} {SW - 13.5}H{W + 8}M{n(bx0)} {SW - 2}H{W + 8}", fill="none", stroke=F["ink"], stroke_width="1.3"))
    o.append(group([lamp(bx0 + 6, SW - 21)], stroke=F["ink"], stroke_width="1.3", fill="none"))

    # Gehweg und Straße
    st = [path(f"M-4 {SW}H{AX - rw0 - 26}M{AX + rw0 + 26} {SW}H{W + 4}M-4 {G}H{AX - rw0 - 30}M{AX + rw0 + 30} {G}H{W + 4}", fill="none", stroke_width="1.6"),
          path(f"M-4 {G + 24}H{W + 4}", fill="none", stroke_dasharray="26 22", stroke_width="1.2", stroke=M["ink"]),
          path(f"M-4 {H - 5}H{W + 4}", fill="none", stroke_width="1.2", stroke=M["ink"])]
    pave = "".join(f"M{n(xx)} {SW}v14" for xx in frange(8, W, 22) if not AX - rw0 - 30 < xx < AX + rw0 + 30)
    st.append(path(pave, fill="none", stroke_width=".7", stroke=B["ink"]))
    o.append(group(st, stroke=F["ink"]))

    # Straßenbäume, Laternen, Litfaßsäulen vor den Häusern
    rng = R("strasse")
    street, trees_f, taken = [], [], []
    for a, b in ((30, GAP[0] - 70), (GAP[1] + 70, QUAY - 30)):
        x, k = a + rng.uniform(0, 40), 0
        while x < b:
            taken.append(x)
            if k % 4 == 2:
                street.append(lamp(x, G - 1))
                x += rng.uniform(40, 70)
            elif k % 9 == 5:
                street.append(litfass(x, G - 1, F))
                x += rng.uniform(46, 70)
            else:
                s = rng.uniform(.56, .86)
                trees_f.append(tree(x, G - 2, s, rng, rng.choice([0, 1, 2, 3, 1, 0, 4])))
                x += rng.uniform(70, 170)
            k += 1
    trees_f.append(tree(QUAY + 12, SW - 9, .66, rng, 3))
    # Fußgänger auf dem Gehweg: nur in den Lücken zwischen Bäumen und Laternen
    rng = R("leute")
    walkers = []
    x = 70.0
    while x < QUAY - 40:
        if all(abs(x - t) > 38 for t in taken) and not GAP[0] - 44 < x < GAP[1] + 44:
            v = rng.choice([0, 2, 0, 1, 2, 3])
            fl = rng.random() < .5
            walkers.append(person(x, G - 3, F, rng.uniform(.96, 1.06), v, flip=fl))
            if v != 3 and rng.random() < .45:
                walkers.append(person(x + (-9.5 if fl else 9.5), G - 3, F, rng.uniform(.9, 1), rng.choice([0, 1, 2]), flip=fl))
            x += rng.uniform(150, 300)
        else:
            x += 12
    o.append(group(walkers))
    o.append(group(street, stroke=F["ink"], stroke_width="1.3", fill="none"))
    o.append(leaves(F, trees_f))

    # Verkehr auf der Querstraße
    # Rechtsverkehr: die hintere Spur fährt nach links, die vordere nach rechts
    tr = [car(204, G + 13, F, flip=True), car(280, G + 37, F, kind=1), car(490, G + 37, F), bus(790, G + 13, F, flip=True),
          cyclist(900, G + 15, F, flip=True), car(990, G + 37, F, kind=2), car(1384, G + 13, F, flip=True, kind=1),
          cyclist(1552, G + 39, F), car(1702, G + 13, F, flip=True), car(1750, G + 37, F), cyclist(2230, G + 15, F, flip=True)]
    o.append(group(tr, stroke=F["ink"], stroke_width="1.3", fill="none"))

    o.append("</svg>")
    return "".join(o) + "\n"


def main():
    svg = build()
    if "--check" in sys.argv:
        old = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if old != svg:
            print("stadt  assets/footer-berlin.svg ist veraltet")
            return 1
        print("stadt  aktuell")
        return 0
    OUT.write_text(svg, encoding="utf-8", newline="\n")
    print(f"stadt  {OUT.relative_to(ROOT)} geschrieben ({len(svg) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
