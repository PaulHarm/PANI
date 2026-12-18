#!/usr/bin/env python3
"""Setzt auf allen Seiten den hellen Footer mit der Berliner Stadtansicht ein.

Aufruf:  python _tools/einmal/fussbereich.py      (danach python _tools/build.py)

Wiederholbar: Ein zweiter Lauf ändert nichts. Je Seite bleiben erhalten:
das Ziel der Bildmarke, ein vorhandener Bildnachweis (`footer-credit`) und auf
den beiden Startseiten die alten Anker (`prinzipien`, `gruender`, `reporting`,
`mieter`). Die Fehlerseite verweist weiter mit führendem Schrägstrich.
Weiterleitungsseiten haben keinen Footer und bleiben unberührt.
Die Zeichnung selbst kommt aus `_tools/stadt.py`.

Inhaberentscheid vom November 2026 (PLATZHALTER.md, Paket „Vertrauen und Belege“):
keine Kontaktdaten im Footer, das IHK-Siegel nur auf den Startseiten und Über uns
(die Zertifizierung lautet auf eine Person). Erst nach Freigabe ändern.

Aufbau: oben Bildmarke, Satz, auf vier Seiten das Siegel und die drei Linkspalten, darunter
der Bildnachweis der Seite (gehört zum Foto der Seite, nicht zur Zeichnung), dann
die Zeichnung über die ganze Breite und unter ihr wie eine Bildunterschrift die
Copyright-Zeile. Diese Leiste ist so hoch, dass die schwebende Mieterservice-Pille
am Seitenende auf ihr liegt und nichts von der Zeichnung verdeckt.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

TEXT = {
    "de": dict(
        tag="Persönlich geführt. In Berlin zu Hause.", navl="Weitere Informationen", addr="Anfahrt und Karte",
        about="ueber-uns.html", ihk_alt="IHK-Siegel: zertifiziert nach § 26a WEG", ihk1="IHK-Zertifizierung", ihk2="nach § 26a WEG",
        city="Gezeichnete Ansicht von Berlin: Gründerzeithäuser, Brandenburger Tor, Fernsehturm und Oberbaumbrücke",
        cols=[
            ("Verwaltung", [("weg.html", "WEG-Verwaltung", ""), ("miethaus.html", "Miethausverwaltung", ""), ("sondereigentum.html", "Sondereigentum (SEV)", ""), ("zinshaus.html", "Zinshäuser &amp; Investoren", "")]),
            ("Leistungen", [("leistungen.html", "Alle Leistungen", ""), ("sanierung.html", "Energetische Sanierung", ""), ("baubetreuung.html", "Baubetreuung", ""), ("reporting.html", "Reporting", "reporting"), ("wechsel.html", "Ihr Wechsel", "")]),
            ("PANI", [("ueber-uns.html", "Über uns", "gruender"), ("mieter.html", "Mieterservice", "mieter"), ("hausverwaltung-verkaufen.html", "Hausverwaltung verkaufen", ""), ("impressum.html", "Impressum", ""), ("datenschutz.html", "Datenschutz", "")]),
        ],
    ),
    "en": dict(
        tag="Personally led. At home in Berlin.", navl="Further information", addr="Directions and map",
        about="en-about.html", ihk_alt="IHK: certified under section 26a WEG", ihk1="IHK certification", ihk2="under section 26a WEG",
        city="Drawn view of Berlin: Gründerzeit houses, Brandenburg Gate, TV Tower and Oberbaum Bridge",
        cols=[
            ("Management", [("en-weg.html", "WEG management", ""), ("en-miethaus.html", "Rental buildings", ""), ("en-sondereigentum.html", "Individual apartments (SEV)", ""), ("en-zinshaus.html", "Zinshaus &amp; investors", "")]),
            ("Services", [("en-services.html", "All services", ""), ("en-renovation.html", "Energy renovation", ""), ("en-construction-support.html", "Construction support", ""), ("en-reporting.html", "Reporting", "reporting"), ("en-switch.html", "Switching to PANI", "")]),
            ("PANI", [("en-about.html", "About us", "gruender"), ("en-tenants.html", "Tenant services", "mieter"), ("en-sell-your-company.html", "Sell your property management firm", ""), ("en-imprint.html", "Legal notice", ""), ("en-privacy.html", "Privacy", "")]),
        ],
    ),
}

SIEGEL_SEITEN = {"index.html", "en.html", "ueber-uns.html", "en-about.html"}

FOOTER = re.compile(r"    <footer class=\"site-footer\">.*?</footer>\n", re.S)


def footer(name, html):
    old = FOOTER.search(html)
    if not old:
        return None
    old = old.group(0)
    lang = "en" if re.search(r'<html lang="en"', html) else "de"
    t = TEXT[lang]
    pre = "/" if name == "404.html" else ""
    home = name in ("index.html", "en.html")
    brand = re.search(r'<a class="brand" href="([^"]+)"', old).group(1)
    v = re.search(r"icons\.svg\?v=([0-9a-f]+)", old).group(1)
    cv = re.search(r"footer-berlin\.svg\?v=([0-9a-f]+)", old)
    cv = cv.group(1) if cv else "0"
    credit = re.search(r'          <span class="footer-credit">.*?</span>\n', old, re.S)
    credit = f'        <p class="footer-note">\n{credit.group(0)}        </p>\n' if credit else ""
    ident = (lambda i: f' id="{i}"' if home and i else "")
    # Je Satz eine Zeile: die Spannen halten "Personally led." und "At home in Berlin." zusammen.
    tag = " ".join(f"<span>{x}</span>" for x in re.split(r"(?<=\.) ", t["tag"]))
    siegel = f'''            <figure class="certification-note">
              <img src="{pre}assets/ihk-26a-weg-siegel-388.png" width="388" height="191" loading="lazy" decoding="async" alt="{t["ihk_alt"]}">
              <figcaption>
                <strong>{t["ihk1"]}</strong><span>{t["ihk2"]}</span>
              </figcaption>
            </figure>
''' if name in SIEGEL_SEITEN else ""
    cols = "".join(
        f'<div class="footer-col"><span class="footer-col-title">{head}</span>'
        + "".join(f'<a href="{pre}{u}"{ident(i)}>{n}</a>' for u, n, i in links)
        + "</div>"
        for head, links in t["cols"]
    )
    return old, f'''    <footer class="site-footer">
      <div class="wrap">
        <div class="footer-top">
          <div class="footer-brand">
            <a class="brand" href="{brand}"><svg class="brand-mark" aria-hidden="true">
                <use href="{pre}assets/icons.svg?v={v}#pani" /></svg><span class="brand-text"><span class="brand-name">PANI</span><span class="brand-sub">Hausverwaltung</span></span></a>
            <p{ident("prinzipien")}>{tag}</p>
{siegel}          </div>
          <nav class="footer-links" aria-label="{t["navl"]}">
            {cols}
          </nav>
        </div>
{credit}      </div>
      <img class="footer-city" src="{pre}assets/footer-berlin.svg?v={cv}" width="2400" height="800" loading="lazy" decoding="async" alt="{t["city"]}">
      <div class="wrap footer-bottom">
        <span>© PANI Hausverwaltung, Berlin</span>
      </div>
    </footer>
'''


def main():
    changed = 0
    for page in sorted(ROOT.glob("*.html")):
        raw = page.read_bytes()
        crlf = b"\r\n" in raw
        html = raw.decode("utf-8").replace("\r\n", "\n")
        got = footer(page.name, html)
        if not got:
            continue
        old, new = got
        if old == new:
            continue
        html = html.replace(old, new)
        if crlf:
            html = html.replace("\n", "\r\n")
        page.write_bytes(html.encode("utf-8"))
        changed += 1
        print("fuss ", page.name)
    print(f"fussbereich: {changed} Datei(en) geschrieben")


if __name__ == "__main__":
    main()
