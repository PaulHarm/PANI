"""Erzeugt index.html der Übergangsseite: Baustelle mit Kran (SVG und ein kleines Skript).
Ohne JavaScript und bei reduzierter Bewegung steht das fertige Haus."""
import re
from pathlib import Path
R = Path(__file__).resolve().parents[2]
baer = re.search(r'<path[^>]*transform="[^"]*"[^>]*d="([^"]+)"', (R / "favicon.svg").read_text(encoding="utf-8"))[1]

def fenster(x, y, w=26, h=40):
    return (f'<rect class="rahmen" x="{x-w/2-4}" y="{y-4}" width="{w+8}" height="{h+8}"/><rect class="glas" x="{x-w/2}" y="{y}" width="{w}" height="{h}"/>'
            f'<path class="sprosse" d="M{x} {y}v{h}M{x-w/2} {y+13}h{w}"/>')
XS = (-100, -50, 0, 50, 100)
eg = ('<rect class="sockel" x="-130" y="-78" width="260" height="78"/><path class="fuge" d="M-130 -58h260M-130 -38h260M-130 -18h260"/>'
      + "".join(fenster(x, -62) for x in (-100, -50, 50, 100))
      + '<path class="tuer" d="M-17 0v-48a17 17 0 0 1 34 0v48z"/><path class="sprosse" d="M0 0v-65"/><rect class="gesims" x="-135" y="-82" width="270" height="7"/>')
og = '<rect class="wand" x="-130" y="-66" width="260" height="66"/>' + "".join(fenster(x, -54) for x in XS) + '<rect class="gesims" x="-133" y="-68" width="266" height="4"/>'
balkon = '<path class="gitter" d="M-24 -10h48M-24 -10v10M-16 -10v10M-8 -10v10M0 -10v10M8 -10v10M16 -10v10M24 -10v10"/><rect class="gesims" x="-28" y="-2" width="56" height="5"/>'
dach = ('<rect class="kamin" x="-84" y="-84" width="16" height="30"/><rect class="kamin" x="66" y="-84" width="16" height="30"/>'
        '<path class="dach" d="M-134 0L-112 -66H112L134 0Z"/>'
        + "".join(f'<path class="gaube" d="M{x-19} -10v-30l19 -14l19 14v30z"/><rect class="glas" x="{x-10}" y="-38" width="20" height="24"/><path class="sprosse" d="M{x} -38v24"/>' for x in (-68, 0, 68))
        + '<rect class="gesims" x="-139" y="-5" width="278" height="8"/>')
teile = [(eg, 500), (og, 422), (og + balkon, 356), (og, 290), (dach, 224)]
haus = "\n".join(f'          <g class="teil" transform="translate(500 {y})">{t}</g>' for t, y in teile)
mast = "".join(f"M736 {y}L764 {y-28}M764 {y}L736 {y-28}M736 {y}H764" for y in range(500, 80, -28))
jib = "".join(f"M{x} 78L{x+12} 60L{x+24} 78" for x in range(140, 736, 24)) + "M150 60H736"
wolke = '<path class="wolke" d="M0 0h92a17 17 0 0 0-8-32a26 26 0 0 0-48-8a20 20 0 0 0-30 16a13 13 0 0 0-6 24z"/>'
baum = lambda x, g: f'<g transform="translate({x} 500) scale({g})"><path class="stamm" d="M0 0v-44"/><circle class="laub" cx="0" cy="-66" r="30"/><circle class="laub" cx="-17" cy="-50" r="19"/><circle class="laub" cx="18" cy="-50" r="20"/></g>'

seite = f'''<!DOCTYPE html>
<html lang="de">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>PANI Hausverwaltung | Hier wird noch gebaut</title>
    <meta name="description" content="Hier wird noch gebaut. PANI Hausverwaltung befindet sich in Gründung, diese Website wird vorbereitet.">
    <link rel="canonical" href="https://www.pani-hv.de/">
    <meta name="theme-color" content="#19382d">
    <link rel="icon" href="favicon.ico" sizes="32x32">
    <link rel="icon" href="favicon.svg" type="image/svg+xml">
    <link rel="apple-touch-icon" href="apple-touch-icon.png">
    <link rel="manifest" href="site.webmanifest">
    <style>
      @font-face {{ font-family: Fraunces; src: url("assets/fonts/fraunces-latin.woff2") format("woff2"); font-weight: 300 600; font-display: swap; }}
      @font-face {{ font-family: Plex; src: url("assets/fonts/plex-latin.woff2") format("woff2"); font-weight: 400 600; font-display: swap; }}
      * {{ box-sizing: border-box; }}
      body {{ margin: 0; min-height: 100vh; display: flex; flex-direction: column; font: 1rem/1.6 Plex, Arial, sans-serif; color: #202d28; background: #f7f7f5; }}
      .wrap {{ width: 100%; max-width: 1080px; margin: 0 auto; padding: 0 24px; }}
      header {{ padding: 28px 0 0; }}
      .marke {{ display: flex; align-items: center; gap: 12px; margin: 0; font: 400 1.25rem/1 Fraunces, Georgia, serif; color: #19382d; }}
      .marke svg {{ height: 40px; width: 24px; fill: #254b3e; }}
      main {{ flex: 1; display: flex; flex-direction: column; justify-content: flex-end; text-align: center; }}
      h1 {{ margin: 28px 0 12px; font: 300 clamp(2.1rem, 6vw, 3.5rem)/1.1 Fraunces, Georgia, serif; color: #19382d; }}
      p {{ margin: 0 0 6px; }}
      a {{ color: #254b3e; text-underline-offset: 3px; }}
      .bau {{ position: relative; margin-top: 12px; }}
      .szene {{ display: block; width: 100%; height: min(clamp(300px, 54vh, 560px), 62.2vw); }}
      .boden {{ position: absolute; left: 0; right: 0; bottom: 0; height: 10.72%; background: #dfe6dc; border-top: 2px solid #254b3e; }}
      .szene {{ position: relative; }}
      button {{ position: absolute; right: 16px; bottom: 8px; padding: 8px 12px; min-height: 40px; border: 0; background: none; font: inherit; font-size: .8125rem; color: #254b3e; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }}
      :focus-visible {{ outline: 2px solid #974f46; outline-offset: 3px; }}
      footer {{ background: #19382d; color: #e6ece7; font-size: .875rem; }}
      footer .wrap {{ padding-top: 28px; padding-bottom: 28px; display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 32px; }}
      footer h2 {{ margin: 0 0 6px; font: 400 1.125rem/1.3 Fraunces, Georgia, serif; color: #fff; }}
      footer a {{ color: #fff; }}
      @media (max-width: 640px) {{ footer .wrap {{ grid-template-columns: 1fr; gap: 24px; }} .bau {{ padding-bottom: 40px; }} .boden {{ height: calc(6.67vw + 40px); }} button {{ right: 8px; bottom: 0; }} }}
      .teil {{ --wand: #b9cdab; --sockel: #96ae86; }}
      .wand {{ fill: var(--wand); }} .sockel {{ fill: var(--sockel); }}
      .wand, .sockel, .gesims, .dach, .kamin, .gaube, .tuer {{ stroke: #254b3e; stroke-width: 2; stroke-linejoin: round; }}
      .gesims, .rahmen {{ fill: #fbfaf5; }} .dach {{ fill: #4a6257; }} .gaube {{ fill: #fbfaf5; }} .kamin {{ fill: #b0705f; }} .tuer {{ fill: #2f5a4a; }}
      .glas {{ fill: #54786c; transition: fill .9s; }} .fertig .glas {{ fill: #f6d488; }}
      .sprosse {{ stroke: #fbfaf5; stroke-width: 2; fill: none; }} .fuge {{ stroke: #254b3e; stroke-opacity: .25; }} .gitter {{ stroke: #254b3e; stroke-width: 2; fill: none; }}
      #haus {{ transition: opacity .7s; }}
      .kran {{ fill: none; stroke: #b9853a; stroke-width: 3; stroke-linejoin: round; }} .kranfest {{ fill: #d9a550; stroke: #8a6126; stroke-width: 2; }}
      .seil {{ stroke: #202d28; stroke-width: 2; fill: none; }}
      .wolke {{ fill: #fff; stroke: #cfd8d0; stroke-width: 2; }} .laub {{ fill: #9db58d; }} .stamm {{ stroke: #7b6650; stroke-width: 6; }}
      .lkw {{ fill: #974f46; stroke: #5e2f29; stroke-width: 2; stroke-linejoin: round; }} .pritsche {{ fill: #54635b; stroke: #202d28; stroke-width: 2; }} .rad {{ fill: #202d28; stroke: #cfd8d0; stroke-width: 4; }}
    </style>
  </head>
  <body>
    <header>
      <div class="wrap"><p class="marke"><svg viewBox="0 0 60 100" aria-hidden="true"><path d="{baer}"/></svg>PANI Hausverwaltung</p></div>
    </header>
    <main>
      <div class="wrap">
        <h1>Hier wird noch gebaut.</h1>
        <p>PANI befindet sich in Gründung. Diese Website wird gerade vorbereitet.</p>
        <p><a href="mailto:info@pani-hv.de">info@pani-hv.de</a></p>
      </div>
      <div class="bau">
        <div class="boden"></div>
        <svg class="szene" viewBox="0 0 900 560" role="img" aria-label="Zeichnung: Ein Kran setzt Stockwerk für Stockwerk ein Berliner Wohnhaus zusammen.">
          <g transform="translate(60 170)">{wolke}</g><g transform="translate(790 230) scale(.8)">{wolke}</g>
          {baum(835, 1)}{baum(872, .75)}{baum(664, .6)}
          <path class="kran" d="M736 500V60M764 500V60{mast}M140 78H840M140 78L150 60{jib}M750 18L200 60M750 18L832 78M736 60L750 18L764 60"/>
          <rect class="kranfest" x="722" y="488" width="56" height="12"/><rect class="kranfest" x="796" y="76" width="42" height="34"/>
          <path class="kranfest" d="M722 82h28v32h-20l-8 -10z"/>
          <g id="haus" class="fertig">
{haus}
          </g>
          <g id="lkw" transform="translate(-420 0)">
            <rect class="pritsche" x="42" y="462" width="276" height="12"/>
            <path class="lkw" d="M318 484v-50h26l16 24v26z"/><path d="M326 441h14l10 16h-24z" fill="#dfe6dc"/>
            <circle class="rad" cx="86" cy="486" r="12"/><circle class="rad" cx="118" cy="486" r="12"/><circle class="rad" cx="268" cy="486" r="12"/><circle class="rad" cx="336" cy="486" r="12"/>
          </g>
          <path class="seil" id="gehaenge" d=""/>
          <g id="katze" transform="translate(300 0)"><rect class="kranfest" x="-14" y="76" width="28" height="10"/></g>
          <path class="seil" id="seil" d="M300 86V120"/>
          <path class="kranfest" id="haken" d="M-7 -8h14v10l-7 7l-7 -7z" transform="translate(300 126)"/>
        </svg>
        <button type="button" id="pause" hidden>Animation anhalten</button>
      </div>
    </main>
    <footer>
      <div class="wrap">
        <section id="impressum">
          <h2>Impressum</h2>
          Niclas Paprocki und Paul Harm<br>Winterfeldtstraße 33<br>10781 Berlin<br>E-Mail: <a href="mailto:info@pani-hv.de">info@pani-hv.de</a>
        </section>
        <section id="datenschutz">
          <h2>Datenschutz</h2>
          Diese Seite wird über GitHub Pages bereitgestellt. Beim Aufruf werden technisch notwendige Daten (IP-Adresse, Zeitpunkt, abgerufene Seite) verarbeitet, Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO. Schreiben Sie uns eine E-Mail, verarbeiten wir Ihre Angaben, um zu antworten. Verantwortlich sind die im Impressum genannten Personen.
        </section>
      </div>
    </footer>
    <script>
      (function () {{
        var ruhe = matchMedia("(prefers-reduced-motion: reduce)");
        var $ = function (id) {{ return document.getElementById(id); }};
        var haus = $("haus"), teile = haus.querySelectorAll(".teil"), lkw = $("lkw"), katze = $("katze"), seil = $("seil"), haken = $("haken"), gehaenge = $("gehaenge"), knopf = $("pause");
        var ZIEL = [500, 422, 356, 290, 224], HOCH = [82, 68, 68, 68, 84], BREIT = [100, 100, 100, 100, 75];
        var FARBEN = [["#b9cdab", "#96ae86"], ["#e6d3a8", "#c9b182"], ["#deb9a8", "#bf9482"], ["#b4c7d3", "#8fa7b6"]];
        var T = 6, PAUSE = 5, RUNDE = 5 * T + PAUSE, LAGER = 180, BAU = 500, OBEN = 104, LEINE = 26, BETT = 462, WEG = 420;
        var zeit = T + .2, zuletzt = 0, laeuft = false, runde = -1;
        function anteil(t, a, b) {{ var p = Math.min(1, Math.max(0, (t - a) / (b - a))); return p * p * (3 - 2 * p); }}
        function zeichne() {{
          var r = Math.floor(zeit / RUNDE), t = zeit % RUNDE, n = Math.min(5, Math.floor(t / T)), s = t - n * T;
          if (r !== runde) {{
            runde = r;
            teile.forEach(function (g) {{ g.style.setProperty("--wand", FARBEN[r % 4][0]); g.style.setProperty("--sockel", FARBEN[r % 4][1]); }});
          }}
          var x = LAGER, y = OBEN, wagen = -WEG, dran = false;
          if (n < 5) {{
            var unten = BETT - HOCH[n] - LEINE, ab = ZIEL[n] - HOCH[n] - LEINE;
            wagen = -WEG + WEG * (anteil(s, 0, 1.2) - anteil(s, 2.6, 3.8));
            x = LAGER + (BAU - LAGER) * (anteil(s, 2.3, 3.6) - anteil(s, 5, 6));
            y = OBEN + (unten - OBEN) * (anteil(s, .5, 1.4) - anteil(s, 1.6, 2.5)) + (ab - OBEN) * (anteil(s, 3.5, 4.4) - anteil(s, 4.6, 5.2));
            dran = s >= 1.5 && s < 4.5;
          }}
          teile.forEach(function (g, i) {{
            var px = BAU, py = ZIEL[i];
            g.style.display = i > n ? "none" : "";
            if (i === n && s < 4.5) {{
              if (dran) {{ px = x; py = y + LEINE + HOCH[i]; }} else {{ px = LAGER + wagen; py = BETT; }}
            }}
            g.setAttribute("transform", "translate(" + px.toFixed(1) + " " + py.toFixed(1) + ")");
          }});
          haus.setAttribute("class", n === 5 && s > .3 ? "fertig" : "");
          haus.style.opacity = n === 5 && s > PAUSE - .8 ? 0 : 1;
          lkw.setAttribute("transform", "translate(" + wagen.toFixed(1) + " 0)");
          katze.setAttribute("transform", "translate(" + x.toFixed(1) + " 0)");
          seil.setAttribute("d", "M" + x.toFixed(1) + " 86V" + y.toFixed(1));
          haken.setAttribute("transform", "translate(" + x.toFixed(1) + " " + y.toFixed(1) + ")");
          gehaenge.setAttribute("d", dran ? "M" + (x - BREIT[n]) + " " + (y + LEINE) + "L" + x + " " + (y + 6) + "L" + (x + BREIT[n]) + " " + (y + LEINE) : "");
        }}
        function messe() {{   // Fahrweg des Lkw bis hinter den Fensterrand
          var k = haus.ownerSVGElement.getBoundingClientRect(), m = Math.min(k.width / 900, k.height / 560);
          WEG = Math.max(0, k.width / m - 900) / 2 + 380;
        }}
        messe(); addEventListener("resize", messe);
        function bild(jetzt) {{
          if (!laeuft) return;
          zeit += Math.min(.1, (jetzt - zuletzt) / 1000); zuletzt = jetzt;
          zeichne(); requestAnimationFrame(bild);
        }}
        function schalte(an) {{
          if (an === laeuft) return;
          laeuft = an; knopf.textContent = an ? "Animation anhalten" : "Animation abspielen";
          if (an) {{ zuletzt = performance.now(); requestAnimationFrame(bild); }}
        }}
        knopf.hidden = false;
        knopf.addEventListener("click", function () {{ schalte(!laeuft); }});
        if (ruhe.matches) knopf.textContent = "Animation abspielen"; else {{ zeichne(); schalte(true); }}
        window.baustelle = function (t) {{ schalte(false); zeit = t; zeichne(); }};
      }})();
    </script>
  </body>
</html>
'''
(R / "index.html").write_text(seite, encoding="utf-8", newline="\n")
