# Werkstatt der Zeichnungen

Der Ordner beginnt mit einem Unterstrich und wird von GitHub Pages (Jekyll) nicht
veröffentlicht; er dient nur als Werkstatt.

- `kit.html`: SVG-Baukasten mit dem gezeichneten Haus (Symbole `#hk-scene`,
  `#hk-building`, `#hk-shadow`, `#hk-trees`, `#hk-window`, `#hk-attic`),
  Farben über CSS-Variablen (`--hk-common`, `--hk-roof`, `--hk-single` usw.).
  Daraus schreibt `_tools/nav.py` die Hausgrafik des Menüs (`assets/nav-house.svg`).
- `quellen/`: große Originale von Bildern, die verkleinert ausgeliefert werden.
- `abgeloest/`: die früheren Zeichnungen der Fragebogen-Karten, je Schritt ein Objekt
  `{wert: "<inneres SVG-Markup>"}`, gezeichnet im Koordinatensystem des Hauses
  (760x590). Sie werden nicht mehr eingesetzt und liegen nur zum Nachlesen dort.

Der Fragebogen (`anfrage.html`, `en-enquiry.html`) zeigt seit Dezember 2026 in allen
Schritten gerenderte Bilder: Häuser (`assets/bau-*.webp`) und aus Haus und Requisiten
zusammengesetzte Karten (`assets/karte-*.webp`). Beides setzt
`_tools/einmal/haeuser3d.py` ein; dort steht auch, woher die Renderdateien kommen.
