#!/usr/bin/env python3
"""Zeichnet die Berliner Stadtansicht des Footers: assets/footer-berlin.svg.

Aufruf:  python _tools/stadt.py            schreibt die Datei
         python _tools/stadt.py --check    schreibt nichts, Fehlercode 1 wenn veraltet

Die Zeichnung ist eine eigene, frei erfundene Ansicht in den PANI-Farben, kein
Abbild eines bestimmten Standorts: vorn eine Reihe Gründerzeithäuser mit
Straßenbäumen, dahinter Dächer und Baumkronen, am Horizont von West nach Ost
Funkturm, Gedächtniskirche, Siegessäule, Reichstag, Brandenburger Tor,
Berliner Dom, Fernsehturm, Rotes Rathaus und Oberbaumbrücke.

Alles entsteht aus festen Zufallszahlen (SEED); ein zweiter Lauf ergibt
dieselbe Datei. Wer die Stadt anders haben will, ändert SEED oder die Listen
unten und lässt danach `python _tools/build.py` laufen.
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


def n(v):
    """Zahl kurz schreiben: höchstens eine Nachkommastelle."""
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    if s == "-0":
        s = "0"
    return s


def pts(*xy):
    return " ".join(n(v) for v in xy)


def rect(x, y, w, h):
    return f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z"


def path(d, **a):
    attrs = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())
    return f'<path d="{d}"{attrs}/>'


def use(ref, x, y, **a):
    attrs = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())
    return f'<use href="#{ref}" x="{n(x)}" y="{n(y)}"{attrs}/>'


def group(inner, **a):
    attrs = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())
    return f"<g{attrs}>{''.join(inner)}</g>"


def place(inner, x, y, s=1.0, flip=False):
    sx = -s if flip else s
    t = f"translate({n(x)} {n(y)})"
    if s != 1 or flip:
        t += f" scale({n2(sx)} {n2(s)})" if flip else f" scale({n2(s)})"
    return f'<g transform="{t}">{"".join(inner)}</g>'


def n2(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s


# ---------------------------------------------------------------------------
# Muster (Schraffuren) und Symbole
# ---------------------------------------------------------------------------

def defs(rng):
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
    # Bäume: Krone erbt fill, Lichter erben stroke.
    for i, (tw, th) in enumerate([(92, 118), (78, 104), (104, 110), (66, 96), (30, 128)]):
        out.append(tree_symbol(f"t{i}", random.Random(SEED * 31 + i), tw, th, poplar=(i == 4)))
    out.append(bush_symbol("bu", random.Random(SEED * 37)))
    return "<defs>" + "".join(out) + "</defs>"


def tree_symbol(tid, rng, tw, th, poplar=False):
    cy = -th * (0.56 if poplar else 0.63)
    rx, ry = tw / 2, th * (0.44 if poplar else 0.36)
    blobs = [f'<ellipse cx="0" cy="{n(cy)}" rx="{n(rx * .8)}" ry="{n(ry * .82)}"/>']
    count = 22 if poplar else 18
    for i in range(count):
        a = 2 * math.pi * i / count + rng.uniform(-.12, .12)
        r = rng.uniform(.17, .26) * tw * (1.5 if poplar else 1)
        if poplar:
            r = rng.uniform(5, 8)
        x = math.cos(a) * rx * rng.uniform(.74, .86)
        y = cy + math.sin(a) * ry * rng.uniform(.76, .9)
        blobs.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"/>')
    # Stamm mit zwei Ästen
    tr = 2.2 if poplar else 3.4
    trunk = f"M{n(-tr)} 0L{n(-tr * .6)} {n(cy * .55)}L{n(-tw * .16)} {n(cy * .9)}L0 {n(cy * .62)}L{n(tw * .14)} {n(cy * .95)}L{n(tr * .6)} {n(cy * .5)}L{n(tr)} 0z"
    # Lichter: kleine Bögen, oben links dichter
    lights = []
    tries = 0
    while len(lights) < (34 if not poplar else 26) and tries < 600:
        tries += 1
        x = rng.uniform(-rx, rx)
        y = cy + rng.uniform(-ry, ry)
        if (x / (rx * .92)) ** 2 + ((y - cy) / (ry * .92)) ** 2 > 1:
            continue
        # unten rechts bleibt es dunkel
        if rng.random() < .5 + .5 * (x / rx * .6 + (y - cy) / ry * .8):
            continue
        s = rng.uniform(2.6, 4.4)
        lights.append(f"M{n(x - s)} {n(y)}q{n(s)} {n(-s * 1.5)} {n(2 * s)} 0")
    shade = []
    for i in range(6):
        a = rng.uniform(-.2, 1.5)
        x = math.cos(a) * rx * rng.uniform(.3, .62)
        y = cy + math.sin(a) * ry * rng.uniform(.3, .62)
        shade.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(rng.uniform(.2, .3) * tw * (.5 if poplar else 1))}"/>')
    return (
        f'<g id="{tid}"><path d="{trunk}" stroke="none"/><g stroke="none">{"".join(blobs)}</g>'
        f'<g stroke="none" fill="currentColor">{"".join(shade)}</g>'
        f'<path d="{"".join(lights)}" fill="none" stroke-width="1.1" stroke-linecap="round"/></g>'
    )


def bush_symbol(tid, rng):
    blobs, lights = [], []
    for i in range(7):
        x = -24 + i * 8 + rng.uniform(-2, 2)
        r = rng.uniform(6, 9)
        blobs.append(f'<circle cx="{n(x)}" cy="{n(-r * .8)}" r="{n(r)}"/>')
        lights.append(f"M{n(x - 3)} {n(-r * 1.1)}q3 -4 6 0")
    return f'<g id="{tid}"><g stroke="none">{"".join(blobs)}<path d="M-30 0h60v-6h-60z"/></g><path d="{"".join(lights)}" fill="none" stroke-width="1" stroke-linecap="round"/></g>'


def tree(c, x, y, s, rng, kind=None):
    kind = rng.randrange(4) if kind is None else kind
    sx = -s if rng.random() < .5 else s
    return f'<use href="#t{kind}" transform="translate({n(x)} {n(y)}) scale({n2(sx)} {n2(s)})" fill="{c["leaf"]}" stroke="{c["hi"]}" color="{c["sh"]}"/>'


# ---------------------------------------------------------------------------
# Häuser
# ---------------------------------------------------------------------------

def front_house(w, rng, c, roof):
    """Gründerzeithaus in Ansicht. Ursprung unten links, y nach oben negativ."""
    k = c["k"]
    gf, fh = 60, 46
    nf = rng.choice([3, 4, 4, 4, 5, 5])
    top = -(gf + nf * fh)
    o = []
    tone = rng.random()
    fac = c["fac"] if tone < .56 else ("#e7efe7" if tone < .84 else c["fac"])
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
    # Erker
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
    bay_top = nf - 1 if nf > 4 or rng.random() < .6 else nf
    if bay:
        bx0, bx1 = xs[bay[0]] - 6, xs[bay[1]] + 22
        by0, by1 = -gf - 3, -(gf + bay_top * fh) - 2
        o.append(path(f"M{n(bx0)} {n(by0)}l5 7h{n(bx1 - bx0 - 10)}l5 -7z", fill=c["roof"]))
        o.append(path(rect(bx0, by1, bx1 - bx0, by0 - by1), fill="#fff"))
        o.append(path(rect(bx1 - 4, by1, 4, by0 - by1), fill=f"url(#d{k})", stroke="none"))
        # Balkon auf dem Erker
        o.append(path(rect(bx0 - 2, by1 - 9, bx1 - bx0 + 4, 9), fill="#fff"))
        o.append(path(rect(bx0 - 2, by1 - 9, bx1 - bx0 + 4, 9), fill=f"url(#v{k})", stroke="none"))
    # Gurtgesims
    o.append(path(rect(-2, -gf - 4, w + 4, 4.5), fill="#fff"))
    # Obergeschosse
    styles = ["wb", "wc", "wa", "wa", "wd"]
    if rng.random() < .4:
        styles = ["we", "wc", "wa", "wa", "wd"]
    arch_top = rng.random() < .35
    wins, darks, balc = [], [], []
    for f in range(nf):
        y = -(gf + f * fh) - 38
        ref = styles[min(f, 3)]
        if f == nf - 1 and arch_top:
            ref = "wd"
        for i, x in enumerate(xs):
            in_bay = bay and bay[0] <= i <= bay[1] and f < bay_top
            r = "wa" if in_bay and ref in ("wb", "we") else ref
            (darks if rng.random() < .13 else wins).append(use(r, x, y))
            if not in_bay and f in (1, 2) and rng.random() < .16:
                balc.append(use("bk", x, y))
    o.append(group(wins, fill=c["glass"]))
    if darks:
        o.append(group(darks, fill=c["roof"]))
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
            ground.append(path(f"M{n(x + 8)} -44V0M{n(x - 3)} -34h22", fill="none", stroke=c["hi"], stroke_width="1"))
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
            ground.append(path("".join(f"M{n(xs[i] + 21)} -42v36" for i in run[:-1]) + f"M{n(x0)} -34H{n(x1)}", fill="none"))
            if rng.random() < .7:
                # Markise
                scal = "".join("q2.5 4 5 0" for _ in range(int((x1 - x0 + 6) / 5)))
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
        o.append(path(f"M-2 {n(ry)}L7 {n(ry - rh)}H{n(w - 7)}L{n(w + 2)} {n(ry)}z", fill=c["roof"]))
        o.append(path(f"M-2 {n(ry)}L7 {n(ry - rh)}H{n(w - 7)}L{n(w + 2)} {n(ry)}z", fill=f"url(#v{k})", stroke="none"))
        dms = [use("dm", x + 8, ry - 2) for i, x in enumerate(xs) if (i % 2 == cols % 2 or cols < 4) and 14 < x < w - 30]
        o.append("".join(dms))
        o.append(chimneys(w, ry - rh, rng, c))
        if roof == "tower":
            tx = -3 if rng.random() < .5 else w - 31
            o.append(path(rect(tx, ry - 30, 34, 30), fill="#fff"))
            o.append(use("wd", tx + 9, ry - 27, fill=c["glass"], transform=""))
            dome = f"M{n(tx - 3)} {n(ry - 30)}h40l-3 -5c2 -16 -8 -24 -17 -40c-9 16 -19 24 -17 40z"
            o.append(path(dome, fill=c["roof"]))
            o.append(path(dome, fill=f"url(#s{k})", stroke="none"))
            o.append(path(f"M{n(tx + 17)} {n(ry - 75)}v-16", fill="none"))
            o.append(f'<circle cx="{n(tx + 17)}" cy="{n(ry - 78)}" r="2.6" fill="{c["dark"]}"/>')
    elif roof == "gable":
        # geschweifter Giebel in der Mitte, flaches Dach daneben
        rh = 20
        o.append(path(f"M-2 {n(ry)}L5 {n(ry - rh)}H{n(w - 5)}L{n(w + 2)} {n(ry)}z", fill=c["roof"]))
        o.append(path(f"M-2 {n(ry)}L5 {n(ry - rh)}H{n(w - 5)}L{n(w + 2)} {n(ry)}z", fill=f"url(#s{k})", stroke="none"))
        cx, gw = w / 2, min(w * .42, 46)
        gab = (f"M{n(cx - gw)} {n(ry)}c0 -14 10 -10 12 -22c2 -10 {n(gw - 20)} -26 {n(gw - 12)} -26"
               f"c8 0 {n(gw - 14)} 16 {n(gw - 12)} 26c2 12 12 8 12 22z")
        o.append(path(gab, fill="#fff"))
        o.append(f'<ellipse cx="{n(cx)}" cy="{n(ry - 22)}" rx="6" ry="8.5" fill="{c["glass"]}"/>')
        o.append(path(f"M{n(cx - gw + 10)} {n(ry - 7)}h{n(2 * gw - 20)}", fill="none"))
        o.append(chimneys(w, ry - rh, rng, c, avoid=(cx - gw, cx + gw)))
    else:  # steiles Ziegeldach mit Zwerchhaus
        rh = rng.choice([44, 50])
        o.append(path(f"M-3 {n(ry)}L{n(w * .12)} {n(ry - rh)}H{n(w * .88)}L{n(w + 3)} {n(ry)}z", fill=c["roof"]))
        o.append(path(f"M-3 {n(ry)}L{n(w * .12)} {n(ry - rh)}H{n(w * .88)}L{n(w + 3)} {n(ry)}z", fill=f"url(#s{k})", stroke="none"))
        cx = w / 2
        o.append(path(f"M{n(cx - 22)} {n(ry)}V{n(ry - 26)}L{n(cx)} {n(ry - 48)}L{n(cx + 22)} {n(ry - 26)}V{n(ry)}z", fill="#fff"))
        o.append(use("wa", cx - 8, ry - 27, fill=c["glass"], transform=f"translate({n(cx * .3)} {n((ry - 27) * .3)}) scale(.7)"))
        o.append(path(f"M{n(cx - 26)} {n(ry - 24)}L{n(cx)} {n(ry - 51)}L{n(cx + 26)} {n(ry - 24)}", fill="none"))
        o.append(chimneys(w, ry - rh, rng, c, avoid=(cx - 26, cx + 26)))
    return o, -ry


def chimneys(w, y, rng, c, avoid=None):
    out = []
    for _ in range(rng.choice([1, 2, 2, 3])):
        x = rng.uniform(12, w - 24)
        if avoid and avoid[0] - 12 < x < avoid[1]:
            continue
        hgt = rng.uniform(10, 17)
        out.append(path(rect(x, y - hgt, 10, hgt + 1), fill="#fff") + path(rect(x, y - hgt, 10, hgt + 1), fill=f"url(#h{c['k']})", stroke="none") + path(f"M{n(x - 1.5)} {n(y - hgt)}h13", fill="none"))
    if rng.random() < .25:
        x = rng.uniform(20, w - 20)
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
        o.append(f'<circle cx="{n(w / 2)}" cy="{n(top - rh * .4)}" r="4" fill="{c["glass"]}"/>')
        rh *= .5
    else:
        rh = 6
        o.append(path(rect(-2, top - 6, w + 4, 6), fill="#fff"))
    for _ in range(rng.choice([1, 2])):
        x = rng.uniform(8, w - 20)
        hgt = rng.uniform(8, 14)
        o.append(path(rect(x, top - rh - hgt, 8, hgt + (rh * .4 if kind == "g" else 0)), fill=c["fac"]))
    return o, -top + rh


# ---------------------------------------------------------------------------
# Wahrzeichen (Ursprung jeweils unten Mitte)
# ---------------------------------------------------------------------------

def fernsehturm(c):
    k = c["k"]
    o = []
    hgt = 500
    sy = -hgt * .56  # Kugelmitte
    o.append(path(f"M-13 0L-5.5 {n(sy + 26)}h11L13 0z", fill=c["fac"]))
    o.append(path(f"M4 0L2 {n(sy + 26)}h3.5L13 0z", fill=f"url(#d{k})", stroke="none"))
    o.append(path(f"M-2 0V{n(sy + 26)}", fill="none", stroke_width=".8"))
    # Kugel
    o.append(f'<circle cx="0" cy="{n(sy)}" r="33" fill="{c["fac"]}"/>')
    o.append(f'<path d="M6 {n(sy - 32.4)}a33 33 0 0 1 0 64.8a52 52 0 0 0 0 -64.8z" fill="url(#d{k})" stroke="none"/>')
    bands = ""
    for dy, sag in ((-20, 5), (-9, 7), (3, 8), (9, 8), (20, 5)):
        hw = math.sqrt(33 ** 2 - dy ** 2)
        bands += f"M{n(-hw)} {n(sy + dy)}q{n(hw)} {sag} {n(2 * hw)} 0"
    o.append(path(bands, fill="none", stroke_width="1"))
    o.append(path(f"M-32.4 {n(sy + 3)}q32.4 8 64.8 0v6q-32.4 8 -64.8 0z", fill=c["dark"], stroke="none"))
    # Antennenträger
    o.append(path(f"M-9 {n(sy - 31.5)}l2 -16h14l2 16", fill=c["fac"]))
    o.append(path(rect(-5.5, sy - 110, 11, 62), fill=c["fac"]))
    o.append(path(rect(-5.5, sy - 110, 11, 62), fill=f"url(#h{k})", stroke="none"))
    o.append(path(f"M-8 {n(sy - 78)}h16M-8 {n(sy - 94)}h16", fill="none"))
    ay = sy - 110
    o.append(path(rect(-3, ay - 86, 6, 86), fill=c["fac"]))
    stripes = "".join(rect(-3, ay - 86 + i * 17, 6, 8.5) for i in range(5))
    o.append(path(stripes, fill=c["dark"], stroke="none"))
    o.append(path(f"M0 {n(ay - 86)}V{n(-hgt)}", fill="none", stroke_width="1.6"))
    return o


def funkturm(c):
    o = []
    hgt = 300
    def hw(t):
        return 40 * (1 - t) ** 1.9 + 4.5
    lv = [0, .1, .2, .3, .37, .45, .53, .61, .69, .77, .84]
    d = ""
    left = "M" + " L".join(f"{n(-hw(t))} {n(-hgt * t)}" for t in [i / 30 * .84 for i in range(31)])
    right = "M" + " L".join(f"{n(hw(t))} {n(-hgt * t)}" for t in [i / 30 * .84 for i in range(31)])
    for a, b in zip(lv, lv[1:]):
        ya, yb, wa_, wb_ = -hgt * a, -hgt * b, hw(a), hw(b)
        d += f"M{n(-wa_)} {n(ya)}L{n(wb_)} {n(yb)}M{n(wa_)} {n(ya)}L{n(-wb_)} {n(yb)}M{n(-wb_)} {n(yb)}H{n(wb_)}"
    o.append(path(left + right, fill="none", stroke_width="1.8"))
    o.append(path(d, fill="none", stroke_width=".9"))
    # Fußbogen
    o.append(path(f"M-40 0q40 -52 80 0", fill="none", stroke_width="1.4"))
    # Restaurant und Plattform
    ry = -hgt * .34
    o.append(path(f"M-24 {n(ry)}l3 9h42l3 -9v-9h-48z", fill=c["fac"]))
    o.append(path(f"M-22 {n(ry - 4.5)}h44", fill="none", stroke_dasharray="3 2", stroke_width="3", stroke=c["dark"]))
    py = -hgt * .84
    o.append(path(f"M-10 {n(py)}h20v-10h-20z", fill=c["fac"]))
    o.append(path(f"M-7 {n(py - 10)}L-3 {n(py - 26)}h6L7 {n(py - 10)}", fill=c["fac"]))
    o.append(path(f"M0 {n(py - 26)}V{n(-hgt)}", fill="none", stroke_width="1.5"))
    return o


def gedaechtniskirche(c):
    k = c["k"]
    o = []
    # Neuer Kirchenbau (Achteck) links, Glockenturm rechts, alte Turmruine in der Mitte
    o.append(path(rect(-74, -46, 50, 46), fill=c["fac"]) + path(rect(-74, -46, 50, 46), fill=f"url(#g{k})", stroke="none"))
    o.append(path("M-76 -46h54", fill="none", stroke_width="2"))
    o.append(path(rect(30, -128, 24, 128), fill=c["fac"]) + path(rect(30, -128, 24, 128), fill=f"url(#g{k})", stroke="none"))
    o.append(path("M42 -128v-12M38 -135h8", fill="none"))
    # Ruine
    ruin = "M-20 0V-96l4 -6V-126l5 -4 2 -18 5 6 3 -22 5 14 4 -8 3 20 5 2 2 14 4 4V-96l4 6V0z"
    o.append(path(ruin, fill=c["fac"]))
    o.append(path("M10 0V-96l4 -6V-122l4 4V-96l4 6V0z", fill=f"url(#d{k})", stroke="none"))
    o.append(f'<circle cx="0" cy="-104" r="8" fill="{c["glass"]}"/>')
    o.append(path("M0 -104v-5M0 -104l3 2", fill="none", stroke_width="1"))
    o.append(path("M-9 -52V-76a5 5 0 0 1 10 0V-52zM4 -52V-76a5 5 0 0 1 10 0V-52zM-7 0V-26a7 7 0 0 1 14 0V0z", fill=c["dark"]))
    o.append(path("M-22 -92h44M-20 -44h40", fill="none"))
    return o


def siegessaeule(c):
    k = c["k"]
    o = []
    o.append(path(rect(-26, -14, 52, 14), fill=c["fac"]))
    o.append(path(rect(-19, -40, 38, 26), fill=c["fac"]) + path(rect(-19, -40, 38, 26), fill=f"url(#v{k})", stroke="none"))
    o.append(path(rect(-22, -45, 44, 5), fill=c["fac"]))
    o.append(path(rect(-6.5, -150, 13, 105), fill=c["fac"]))
    o.append(path(rect(1.5, -150, 5, 105), fill=f"url(#d{k})", stroke="none"))
    o.append(path("M-8 -76h16M-8 -108h16M-8 -138h16", fill="none", stroke_width="2"))
    o.append(path("M-10 -150h20l-2 -6h-16z", fill=c["fac"]))
    # Viktoria
    vic = ("M-4.5 -156L-1.6 -173h3.2L4.5 -156zM-1 -171q-10 -2 -13 -15q8 3 13 9zM1 -171q10 -2 13 -15q-8 3 -13 9z"
           "M-2.6 -176.5a2.6 2.6 0 1 0 5.2 0a2.6 2.6 0 1 0 -5.2 0")
    o.append(path(vic, fill=c["dark"], stroke="none"))
    o.append(path("M1.5 -172l6 -11M-7 -157V-190M-9.5 -186h5", fill="none", stroke_width="1.2", stroke=c["dark"]))
    o.append(f'<circle cx="8.6" cy="-185.4" r="2.6" fill="none" stroke="{c["dark"]}" stroke-width="1.2"/>')
    return o


def reichstag(c):
    k = c["k"]
    o = []
    o.append(path(rect(-120, -58, 240, 58), fill=c["fac"]))
    win = "".join(rect(x, -46, 6, 13) + rect(x, -24, 6, 13) for x in list(range(-92, -38, 12)) + list(range(42, 96, 12)))
    o.append(path(win, fill=c["glass"], stroke_width=".9"))
    for x in (-124, 96):
        o.append(path(rect(x, -80, 28, 80), fill=c["fac"]))
        o.append(path(rect(x - 2, -86, 32, 6), fill=c["fac"]))
        o.append(path(rect(x + 20, -80, 8, 80), fill=f"url(#d{k})", stroke="none"))
        o.append(path(rect(x + 8, -66, 7, 16) + rect(x + 8, -40, 7, 16), fill=c["glass"], stroke_width=".9"))
        o.append(path(f"M{x + 14} -86v-16l8 3-8 3", fill="none", stroke_width="1"))
    # Portikus
    o.append(path(rect(-36, -52, 72, 52), fill=c["fac"]))
    o.append(path("".join(rect(x, -50, 5, 50) for x in range(-32, 30, 12)), fill="#fff"))
    o.append(path("M-40 -52L0 -74 40 -52z", fill=c["fac"]))
    o.append(path("M-124 -58h248", fill="none"))
    # Kuppel
    o.append(path("M-36 -58a36 34 0 0 1 72 0z", fill=c["glass"]))
    ribs = "".join(f"M0 -92Q{x} -84 {x} -58" for x in (-27, -18, -9, 0, 9, 18, 27))
    o.append(path(ribs + "M-34 -70h68M-27 -81h54", fill="none", stroke_width=".8"))
    o.append(path("M0 -92v-8", fill="none"))
    return o


def brandenburger_tor(c):
    k = c["k"]
    o = []
    for x in (-112, 80):
        o.append(path(rect(x, -44, 32, 44), fill=c["fac"]))
        o.append(path(f"M{x - 3} -44L{x + 16} -56 {x + 35} -44z", fill=c["fac"]))
        o.append(path("".join(rect(x + 4 + i * 9, -40, 3, 40) for i in range(3)), fill="#fff", stroke_width=".8"))
    o.append(path(rect(-76, -4, 152, 4), fill=c["fac"]))
    cols = [-72, -47, -22, 12, 37, 62]
    o.append(path("".join(rect(x, -66, 10, 62) for x in cols), fill=c["fac"]))
    o.append(path("".join(rect(x + 6, -66, 4, 62) for x in cols), fill=f"url(#d{k})", stroke="none"))
    o.append(path(rect(-78, -80, 156, 14), fill=c["fac"]))
    o.append(path("M-78 -73h156", fill="none", stroke_dasharray="6 4", stroke_width="2.4"))
    o.append(path(rect(-70, -96, 140, 16), fill=c["fac"]))
    o.append(path(rect(-30, -102, 60, 6), fill=c["fac"]))
    # Quadriga von vorn: vier Pferde, Wagen, Viktoria mit Stab
    q = "".join(f"M{x - 4} -102v-9q0 -4 3 -5l-1.2 -5 2.2 -3.4 2.2 3.4-1.2 5q3 1 3 5v9z" for x in (-17, -6, 6, 17))
    q += "M-6 -110h12v-8h-12zM-3 -118l1.6 -12h2.8l1.6 12zM-2.2 -132.6a2.2 2.2 0 1 0 4.4 0a2.2 2.2 0 1 0 -4.4 0M-1 -128q-7 -1 -9 -9q6 2 9 5z"
    o.append(path(q, fill=c["dark"], stroke="none"))
    o.append(path("M5 -116V-143", fill="none", stroke_width="1.2", stroke=c["dark"]))
    o.append(f'<circle cx="5" cy="-146" r="2.8" fill="none" stroke="{c["dark"]}" stroke-width="1.2"/>')
    return o


def berliner_dom(c):
    k = c["k"]
    o = []
    o.append(path(rect(-84, -70, 168, 70), fill=c["fac"]))
    # Ecktürme
    for x in (-88, 60):
        o.append(path(rect(x, -112, 28, 112), fill=c["fac"]))
        o.append(path(rect(x + 20, -112, 8, 112), fill=f"url(#d{k})", stroke="none"))
        o.append(path(f"M{x - 2} -112h32M{x - 1} -74h30", fill="none"))
        o.append(path(f"M{x + 2} -112a12 15 0 0 1 24 0z", fill=c["roof"]))
        o.append(path(f"M{x + 14} -127v-14M{x + 11} -136h6", fill="none", stroke_width="1.1"))
        o.append(path(f"M{x + 9} -84V-100a5 5 0 0 1 10 0V-84zM{x + 9} -30V-52a5 5 0 0 1 10 0V-30z", fill=c["dark"]))
    # Portal
    o.append(path("M-26 0V-46a26 26 0 0 1 52 0V0z", fill="#fff"))
    o.append(path("M-17 0V-42a17 17 0 0 1 34 0V0z", fill=c["dark"]))
    o.append(path("".join(rect(x, -56, 5, 56) for x in (-52, -40, 35, 47)), fill="#fff"))
    o.append(path("M-86 -70h172", fill="none", stroke_width="2"))
    # Tambour und Hauptkuppel
    o.append(path(rect(-44, -96, 88, 26), fill=c["fac"]))
    o.append(path("".join(rect(x, -92, 6, 18) for x in range(-38, 36, 11)), fill=c["dark"], stroke="none"))
    o.append(path("M-48 -96a48 50 0 0 1 96 0z", fill=c["roof"]))
    o.append(path("M10 -145a48 50 0 0 1 38 49h-22q0 -34 -16 -49z", fill=f"url(#d{k})", stroke="none"))
    ribs = "".join(f"M0 -146Q{x} -134 {x} -96" for x in (-34, -20, -7, 7, 20, 34))
    o.append(path(ribs, fill="none", stroke_width=".9"))
    o.append(path("M-7 -144h14v-14h-14z", fill=c["fac"]))
    o.append(path("M-8 -158a8 9 0 0 1 16 0z", fill=c["roof"]))
    o.append(path("M0 -167v-18M-4 -179h8", fill="none", stroke_width="1.3"))
    return o


def rotes_rathaus(c):
    k = c["k"]
    o = []
    o.append(path(rect(-70, -56, 140, 56), fill=c["fac"]) + path(rect(-70, -56, 140, 56), fill=f"url(#h{k})", stroke="none"))
    win = "".join(f"M{x} -10V-30a4 4 0 0 1 8 0V-10z" for x in list(range(-62, -18, 13)) + list(range(22, 66, 13)))
    o.append(path(win, fill=c["glass"], stroke_width=".9"))
    o.append(path("M-72 -56h144M-70 -38h140", fill="none"))
    o.append(path(rect(-15, -128, 30, 128), fill=c["fac"]) + path(rect(-15, -128, 30, 128), fill=f"url(#h{k})", stroke="none"))
    o.append(path(rect(-18, -134, 36, 6), fill=c["fac"]))
    o.append(path("M-9 -98V-118a4 4 0 0 1 8 0V-98zM1 -98V-118a4 4 0 0 1 8 0V-98z", fill=c["dark"]))
    o.append(f'<circle cx="0" cy="-78" r="7" fill="#fff"/>')
    o.append(path(rect(-11, -152, 22, 18), fill=c["fac"]))
    o.append(path("M-13 -152h26M0 -152v-22l10 4-10 4", fill="none"))
    o.append(path("M-6 0V-18a6 6 0 0 1 12 0V0z", fill=c["dark"]))
    return o


def hochhaus(c, w=46, hgt=190):
    k = c["k"]
    o = [path(rect(-w / 2, -hgt, w, hgt), fill=c["fac"])]
    o.append(path(rect(-w / 2, -hgt, w - 9, hgt), fill=f"url(#g{k})", stroke="none"))
    o.append(path(rect(w / 2 - 9, -hgt, 9, hgt), fill=f"url(#d{k})", stroke="none"))
    o.append(path(f"M{n(-w / 2 + 6)} {n(-hgt)}v-9h{n(w * .4)}v9", fill=c["fac"]))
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
    d = f"M{n(x0)} 0V-40H{n(-x0)}V0"
    for i in range(arches):
        xa = x0 + i * aw + 6
        d += f"M{n(xa)} 0V-14a{n((aw - 12) / 2)} 16 0 0 1 {n(aw - 12)} 0V0"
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
    # Türme
    for x in (-34, 14):
        o.append(path(rect(x, -128, 20, 128), fill=c["fac"]) + path(rect(x, -128, 20, 128), fill=f"url(#h{k})", stroke="none"))
        o.append(path(f"M{x - 3} -128h26v-6h-26zM{x - 1} -134L{x + 10} -172 {x + 21} -134z", fill=c["roof"]))
        o.append(path(f"M{x + 10} -172v-12", fill="none"))
        o.append(path(f"M{x + 6} -96V-110a4 4 0 0 1 8 0V-96z", fill=c["dark"]))
        o.append(path(f"M{x + 3} 0V-30a7 7 0 0 1 14 0V0z", fill=PAPER))
    # U-Bahn
    tr = ""
    for i in range(4):
        tx = x0 + 70 + i * 47
        if -40 < tx < 40:
            continue
        o.append(path(rect(tx, -85, 44, 13), fill=c["roof"]))
        tr += "".join(rect(tx + 4 + j * 9, -82, 6, 5) for j in range(4))
    o.append(path(tr, fill="#fff", stroke_width=".7"))
    return o


def frange(a, b, step):
    v = a
    while v <= b:
        yield v
        v += step


# ---------------------------------------------------------------------------
# Kleinteile
# ---------------------------------------------------------------------------

def cloud(x, y, s, rng):
    d = (f"M{n(x)} {n(y)}h{n(120 * s)}a{n(14 * s)} {n(14 * s)} 0 0 0 {n(-6 * s)} {n(-24 * s)}"
         f"a{n(22 * s)} {n(22 * s)} 0 0 0 {n(-38 * s)} {n(-12 * s)}a{n(26 * s)} {n(26 * s)} 0 0 0 {n(-46 * s)} {n(8 * s)}"
         f"a{n(15 * s)} {n(15 * s)} 0 0 0 {n(-30 * s)} {n(28 * s)}z")
    lines = f"M{n(x + 18 * s)} {n(y + 9 * s)}h{n(70 * s)}M{n(x + 52 * s)} {n(y + 17 * s)}h{n(34 * s)}"
    return path(d, fill=PAPER) + path(lines, fill="none")


def lamp(x, y):
    return (f'<path d="M{n(x)} {n(y)}v-56M{n(x - 2.5)} {n(y)}h5M{n(x - 2)} {n(y - 12)}h4" fill="none" stroke-width="1.6"/>'
            f'<path d="M{n(x - 5)} {n(y - 56)}h10l-2.5 -11h-5zM{n(x - 6)} {n(y - 67)}h12l-6 -6z" fill="#fff"/>')


def litfass(x, y, c):
    return (path(rect(x - 8, y - 32, 16, 32), fill="#fff") + path(f"M{n(x - 10)} {n(y - 32)}h20l-3 -5h-14zM{n(x - 5)} {n(y - 37)}q5 -9 10 0", fill=c["roof"])
            + path(rect(x - 6, y - 28, 5, 9) + rect(x + 1, y - 26, 5, 12) + rect(x - 6, y - 16, 6, 10), fill=c["glass"], stroke_width=".7"))


def car(x, y, c, flip=False):
    d = "M0 0v-7q0 -2 3 -2.4l5 -1.1q6 -6.5 13 -6.5h9q7 0 12 6.5l7 1.5q3 .6 3 3v6z"
    wn = "M11 -10.5q4 -4.5 9 -4.5h2v4.5zM24.5 -15h5q5 0 9 4.5h-14z"
    inner = [path(d, fill="#fff"), path(wn, fill=c["glass"], stroke_width=".8"),
             f'<circle cx="11" cy="0" r="4.4" fill="{c["dark"]}"/><circle cx="40" cy="0" r="4.4" fill="{c["dark"]}"/>']
    return place(inner, x, y - 4.4, 1, flip)


def bus(x, y, c):
    inner = [path("M0 0v-34q0 -4 4 -4h82q4 0 4 4v34z", fill="#fff"),
             path("".join(rect(5 + i * 12, -34, 9.5, 9) for i in range(7)) + "".join(rect(5 + i * 12, -19, 9.5, 9) for i in range(5)) + rect(66, -19, 9, 17), fill=c["glass"], stroke_width=".8"),
             path("M0 -22.5h90M0 -6h62", fill="none", stroke_width="1"),
             f'<circle cx="17" cy="0" r="5" fill="{c["dark"]}"/><circle cx="52" cy="0" r="5" fill="{c["dark"]}"/><circle cx="80" cy="0" r="5" fill="{c["dark"]}"/>']
    return place(inner, x, y - 5, 1)


def boat(x, y, c):
    inner = [path("M-58 -9h116l-10 9h-98z", fill="#fff"), path(rect(-40, -20, 72, 11), fill="#fff"),
             path("".join(rect(-36 + i * 10, -17.5, 7, 6) for i in range(7)), fill=c["glass"], stroke_width=".7"),
             path("M-44 -20h80M-20 -20v-8h30v8M40 -9v-16l9 3-9 3", fill="none")]
    return place(inner, x, y, 1)


# ---------------------------------------------------------------------------
# Aufbau
# ---------------------------------------------------------------------------

def row(rng, c, x0, x1, base, scale, maker, wr, gaps=(), tree_chance=.4, jitter=10):
    """Eine Häuserreihe von x0 bis x1; gibt SVG-Teile zurück."""
    out, x = [], x0
    while x < x1:
        w = rng.uniform(*wr)
        skip = any(a < x + w * scale / 2 < b for a, b in gaps)
        if not skip:
            parts, _h = maker(w, rng, c)
            y = base + rng.uniform(-jitter, 0)
            out.append(place(parts, x, y, scale))
        x += w * scale + (rng.uniform(4, 26) * scale if rng.random() < .22 else 0)
    return out


def trees_band(rng, c, x0, x1, base, s0, s1, density, wave=0.0, poplars=.08):
    out = []
    x = x0
    items = []
    while x < x1:
        s = rng.uniform(s0, s1)
        y = base + rng.uniform(-8, 8) + wave * math.sin(x / 90)
        kind = 4 if rng.random() < poplars else None
        items.append((y, tree(c, x, y, s, rng, kind)))
        x += rng.uniform(.5, 1.1) * 70 * s / density
    items.sort(key=lambda t: t[0])
    return [t for _, t in items]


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


def house_row(rng, c, x0, x1, base, scale, roofs):
    """Vordere Reihe: füllt x0 bis x1 lückenlos."""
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
        parts, _h = front_house(w, rng, c, roofs[i % len(roofs)])
        out.append(place(parts, x, base, scale))
        x += w * scale
    return out


def build():
    rng = random.Random(SEED)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" stroke-linejoin="round" stroke-linecap="round">',
         defs(rng)]
    SW = G - 14          # Gehweg-Oberkante: hier stehen die vorderen Häuser
    AX = 1200            # Achse des Boulevards
    VY = 574             # Fluchtpunkt = Fuß des Tors
    GAP = (972, 1428)    # Öffnung der vorderen Reihe
    QUAY = 1962

    # Himmel
    sky = [cloud(300, 118, 1.1, rng), cloud(770, 78, .8, rng), cloud(1130, 150, .6, rng), cloud(1420, 70, .9, rng),
           cloud(2080, 150, 1.0, rng), cloud(2250, 262, .6, rng), cloud(30, 232, .55, rng)]
    birds = "".join(f"M{n(x)} {n(y)}q4 -5 8 0q4 -5 8 0" for x, y in ((560, 180), (590, 168), (612, 186), (1640, 88), (1668, 102), (2010, 70), (1010, 196), (1034, 208)))
    sky.append(path(birds, fill="none"))
    o.append(group(sky, stroke=B["ink"], stroke_width="1.3", fill="none"))

    # Wahrzeichen am Horizont, von West nach Ost
    lm = []
    lm.append(place(funkturm(L), 214, 404, .94))
    lm.append(place(hochhaus(L, 40, 118), 452, 386, 1))
    lm.append(place(gedaechtniskirche(L), 566, 372, 1.3))
    lm.append(place(siegessaeule(L), 866, 470, 1.22))
    lm.append(place(kran(L), 1010, 420, .7))
    lm.append(place(reichstag(L), 1536, 428, 1.0))
    lm.append(place(hochhaus(L, 48, 200), 1902, 396, 1))
    lm.append(place(hochhaus(L, 34, 118), 1946, 396, 1))
    lm.append(place(berliner_dom(L), 1726, 398, 1.0))
    lm.append(place(fernsehturm(L), 1846, 404, .76))
    lm.append(place(rotes_rathaus(L), 2030, 420, 1.0))
    lm.append(place(kran(L), 1392, 400, .62, flip=True))
    o.append(group(lm, stroke=L["ink"], stroke_width="1.3", fill="none"))

    # Spree und Oberbaumbrücke (rechts)
    wl = ""
    for i in range(26):
        y = 508 + i * 9.6
        x = 1990 + rng.uniform(0, 60) - i * 2
        while x < 2400:
            ln = rng.uniform(26, 90)
            wl += f"M{n(x)} {n(y)}q{n(ln / 4)} -3 {n(ln / 2)} 0t{n(ln / 2)} 0"
            x += ln + rng.uniform(18, 70)
    o.append(path(wl, fill="none", stroke=B["ink"], stroke_width="1.1"))
    o.append(group([place(oberbaumbruecke(M, 430), 2196, 520, 1.0)], stroke=M["ink"], stroke_width="1.3", fill="none"))

    # Hintere Dächerreihe; der Tiergarten bleibt frei
    tier = (742, 1650)
    back = row(rng, B, -20, 2010, 408, .5, mid_house, (70, 130), gaps=[tier], jitter=16)
    o.append(group(back, stroke=B["ink"], stroke_width="1.6", fill="none"))
    for a, b in ((-10, 150), (250, 420), (640, 760), (1640, 1700), (1960, 2010)):
        o.append(group(trees_band(rng, B, a, b, 416, .36, .52, 1.1, poplars=.2)))
    # Tiergarten: Baumkronen in Staffeln
    o.append(group(trees_band(rng, B, tier[0], tier[1], 486, .46, .66, 1.5, wave=5)))
    o.append(group(trees_band(rng, B, tier[0] + 20, tier[1] - 10, 516, .5, .7, 1.2, wave=4, poplars=.03)))

    # Mittlere Reihe
    mid = row(rng, M, -30, 1996, 536, .72, mid_house, (72, 128), gaps=[(770, 1640)], jitter=14)
    o.append(group(mid, stroke=M["ink"], stroke_width="1.4", fill="none"))
    o.append(group(trees_band(rng, M, -10, 760, 552, .56, .8, .8, poplars=.08)))
    o.append(group(trees_band(rng, M, 760, 1650, 566, .58, .84, 1.25, wave=5, poplars=.03)))
    o.append(group(trees_band(rng, M, 1650, 2000, 552, .56, .8, .8, poplars=.08)))
    o.append(group(trees_band(rng, M, 2014, 2420, 598, .5, .7, .9, wave=4)))

    # Platz und Boulevard in der Mitte
    plaza = [path(f"M{GAP[0] - 4} {SW + 1}V{VY - 2}H{GAP[1] + 4}V{SW + 1}z", fill=PAPER, stroke="none")]
    rays = "".join(f"M{n(AX + dx * .1)} {VY + 3}L{n(AX + dx)} {SW}" for dx in (-420, -330, -250, 250, 330, 420))
    plaza.append(path(rays, fill="none", stroke=B["hi"], stroke_width="1"))
    o.append(group(plaza))
    o.append(group([place(brandenburger_tor(M), AX, VY, 1.34)], stroke=M["ink"], stroke_width="1.05", fill="none"))
    # Fahrbahn
    rw0, rw1 = 150, 15
    road = [path(f"M{AX - rw0} {SW}L{AX - rw1} {VY}M{AX + rw0} {SW}L{AX + rw1} {VY}", fill="none", stroke_width="1.5"),
            path(f"M{AX - rw0 - 26} {SW}L{AX - rw1 - 3} {VY}M{AX + rw0 + 26} {SW}L{AX + rw1 + 3} {VY}", fill="none", stroke_width=".9", stroke=M["ink"])]
    dash = ""
    for i in range(12):
        f0, f1 = 1 / (1 + i * .42), 1 / (1 + (i + .45) * .42)
        dash += f"M{AX} {n(VY + (SW - VY) * f0)}V{n(VY + (SW - VY) * f1)}"
    road.append(path(dash, fill="none", stroke_width="1.1", stroke=M["ink"]))
    o.append(group(road, stroke=F["ink"]))
    # Linden in Flucht, hinten zuerst
    lind = []
    for i in range(10, -1, -1):
        f = 1 / (1 + i * .36)
        c = F if f > .34 else M
        y = VY + (SW - 4 - VY) * f
        for side in (-1, 1):
            x = AX + side * (rw0 + 62) * f
            lind.append(tree(c, x, y, 1.02 * f, rng, (i + (side > 0)) % 4))
    veh = []
    for dx, f, kind in ((-70, .2, "car"), (62, .3, "bus"), (-58, .46, "car"), (70, .7, "car"), (-66, .86, "car")):
        parts = bus_front(F) if kind == "bus" else car_front(F)
        veh.append(place(parts, AX + dx * f, VY + (SW - VY) * f, 1.5 * f))
    o.append(group(veh, stroke=F["ink"], stroke_width="1.2", fill="none"))
    o.append(group(lind))

    # Vordere Häuserreihe, links und rechts des Boulevards
    roofs = ["mansard", "gable", "mansard", "steep", "tower", "mansard", "gable", "steep", "mansard", "tower"]
    front = house_row(rng, F, -46, GAP[0], SW, .86, roofs) + house_row(rng, F, GAP[1], QUAY - 2, SW, .86, roofs[3:] + roofs[:3])
    o.append(group(front, stroke=F["ink"], stroke_width="1.45", fill="none"))

    # Ufermauer, Wasser vorn, Schiff
    wl = ""
    for j in range(13):
        y = 648 + j * 12
        xx = QUAY + 44 + rng.uniform(0, 50)
        while xx < W:
            ln = rng.uniform(40, 120)
            wl += f"M{n(xx)} {n(y)}q{n(ln / 4)} -4 {n(ln / 2)} 0t{n(ln / 2)} 0"
            xx += ln + rng.uniform(24, 90)
    o.append(path(wl, fill="none", stroke=M["ink"], stroke_width="1.3"))
    o.append(group([boat(2128, 676, F)], stroke=F["ink"], stroke_width="1.3", fill="none"))
    o.append(path(f"M{QUAY - 2} {SW}h30v-9h-30zM{QUAY + 28} {H}V{SW - 9}", fill="#fff", stroke=F["ink"], stroke_width="1.5"))

    # Gehweg und Straße
    st = [path(f"M-4 {SW}H{AX - rw0 - 26}M{AX + rw0 + 26} {SW}H{QUAY + 28}M-4 {G}H{AX - rw0 - 30}M{AX + rw0 + 30} {G}H{QUAY + 28}", fill="none", stroke_width="1.6"),
          path(f"M-4 {G + 24}H{QUAY + 28}", fill="none", stroke_dasharray="26 22", stroke_width="1.2", stroke=M["ink"]),
          path(f"M-4 {H - 5}H{QUAY + 28}", fill="none", stroke_width="1.2", stroke=M["ink"])]
    pave = "".join(f"M{n(xx)} {SW}v14" for xx in frange(8, QUAY + 20, 22) if not AX - rw0 - 30 < xx < AX + rw0 + 30)
    st.append(path(pave, fill="none", stroke_width=".7", stroke=B["ink"]))
    o.append(group(st, stroke=F["ink"]))

    # Straßenbäume, Laternen, Litfaßsäulen vor den Häusern
    street = []
    for a, b in ((30, GAP[0] - 40), (GAP[1] + 40, QUAY - 30)):
        x, k = a + rng.uniform(0, 40), 0
        while x < b:
            if k % 4 == 2:
                street.append(lamp(x, G - 1))
                x += rng.uniform(40, 70)
            elif k % 9 == 5:
                street.append(litfass(x, G - 1, F))
                x += rng.uniform(46, 70)
            else:
                s = rng.uniform(.56, .86)
                street.append(tree(F, x, G - 2, s, rng, rng.choice([0, 1, 2, 3, 1, 0])))
                x += rng.uniform(70, 170)
            k += 1
    street.append(tree(F, QUAY + 12, SW - 9, .7, rng, 3))
    o.append(group(street, stroke=F["ink"], stroke_width="1.3", fill="none"))

    # Verkehr auf der Querstraße
    tr = [car(150, G + 13, F), car(520, G + 37, F, flip=True), bus(700, G + 13, F), car(1010, G + 37, F, flip=True),
          car(1330, G + 13, F), car(1640, G + 13, F), car(1790, G + 37, F, flip=True), car(330, G + 37, F, flip=True)]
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
