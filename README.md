# PANI Hausverwaltung Berlin

Statische Website für GitHub Pages (www.pani-hv.de). 41 HTML-Dateien: 36 Seiten in Deutsch und Englisch, vier Weiterleitungsseiten und die Fehlerseite. Kein Build-Schritt für die Auslieferung, keine Laufzeitabhängigkeiten.

## Lokal ansehen

```sh
python -m http.server 8765 --bind 127.0.0.1
```

Vorschau: http://127.0.0.1:8765. HTTP verwenden, damit externe SVG-Symbole zuverlässig geladen werden.

## Werkzeuge

Menü, Kopfzeilen und Versionen werden erzeugt, nicht von Hand gepflegt:

```sh
python _tools/build.py            # Menü, Kopf-Block, Versionen, Brotkrumen-Daten, Sitemap
python _tools/build.py --check    # schreibt nichts, meldet Veraltetes
node --test tests/*.test.cjs
node _tools/linkcheck.cjs
python _tools/stadt.py            # nur nach Änderungen an der Stadtansicht des Footers, danach build.py
```

Nach jeder Änderung an HTML, CSS, JS, SVG, Icons oder Manifest `build.py` laufen lassen, und zwar vor dem Commit. Einzelheiten stehen in `_tools/LIESMICH.md`. Der Ordner `_tools/` beginnt mit einem Unterstrich und wird deshalb nicht veröffentlicht; dasselbe gilt für `_illus/`. Die Datei `_config.yml` hält außerdem `README.md`, `PLATZHALTER.md`, `RECHTSSICHERHEIT.md` und `tests/` von der Website fern. Es gibt bewusst kein `.nojekyll`.

Weitere Helfer in `_tools/`: `varianten.py` (WebP-Varianten der Fotos aus den großen Originalen), `bilder.py` (kleines Siegel), `css_tot.py` (findet ungenutzte CSS-Regeln), `shot.cjs`, `shots.cjs` und `shotdiff.py` (Aufnahmen und Bildvergleich), `mobile-audit.cjs`, `measure.cjs`, `eval.cjs`, `ashot.cjs`. Unter `_tools/einmal/` liegen die Umstellungsskripte der Runde vom November 2026 (`cta.py`, `titel.py`); sie sind wiederholbar, werden aber im Alltag nicht gebraucht.

## Aufbau

- `index.html` und `en.html`: Startseiten. Oben ein Titelbild über die ganze Fensterfläche mit Überschrift, kurzem Text und Anfrage-Knopf; darunter das interaktive Haus mit den drei Verwaltungsformen, ein kurzer Wechselhinweis und der Kontaktbereich. Beim ersten Aufruf läuft ein kurzer Auftakt mit der Bildmarke (reines CSS, unter einer Sekunde bis zum Bild); er entfällt bei reduzierter Bewegung und beim Wechsel von einer anderen Seite der Website (ein kleines Skript am Anfang von `<body>` liest dafür nur `document.referrer`, es wird nichts gespeichert). Über dem Titelbild ist die Kopfzeile durchsichtig (Klasse `is-clear`, gesetzt von `site.js`); ohne JavaScript bleibt sie weiß. Der Rahmen `.hero-media` ist für einen späteren Hintergrundfilm vorbereitet: ein `<video>` darin liegt über dem Standbild. Der Anfrage-Knopf wechselt mit der Auswahl und führt zum Fragebogen. Das kurze Kontaktformular im Kontaktbereich ist fest sichtbar. Bestehende Abschnittsanker bleiben erreichbar.
- `assets/home.css`: ausschließlich für die beiden Startseiten. Native Radiofelder steuern über CSS `:has()` die Gebäudehervorhebung und den zugehörigen Kurztext auch ohne JavaScript. Bei reduzierter Bewegung wechseln die Farben unmittelbar. Ohne `:has()` bleiben alle Leistungstexte und Links sichtbar.
- `anfrage.html` und `en-enquiry.html`: Fragebogen in bis zu sieben Schritten (`assets/enquiry.js`, `assets/enquiry.css`). Eine Vorauswahl kommt über `?type=` (weg, miethaus, wohnung, zinshaus, sanierung, baubetreuung, reporting, wechsel). Alle Karten zeigen gerenderte Bilder: Häuser aus dem Modell der Startseite, dazu Figuren, Papiere, Schlüssel, Kalender und Berlin-Karten im selben Licht. Ohne JavaScript zeigt die Seite einen Hinweis und den direkten Weg per E-Mail.
- `leistungen.html` und `en-services.html`: Leistungsübersicht. Oben die drei Verwaltungsarten (Abschnitt `#verwaltung`), dann fünf Wegmarken der Zusammenarbeit, eine Slideshow mit vier besonderen Anforderungen (zwei Folien führen zu Abschnitten der Zinshaus-Seite), beides mit gerenderten Häusern, Sanierung und Baubetreuung mit Fotos, am Ende ein Anfrage-Knopf.
- `weg.html`, `miethaus.html`, `sondereigentum.html` und Spiegel: die drei Verwaltungsarten.
- `zinshaus.html` und `en-zinshaus.html`: gebündelte Seite für Zinshäuser, Investoren und Bestandshalter mit den Ankern `#zinshaus`, `#investoren`, `#bestandshalter`.
- `investoren.html`, `bestandshalter.html`, `en-investors.html`, `en-portfolio-holders.html`: Weiterleitungsseiten auf die Zinshaus-Seite (`meta refresh`, `noindex`, ohne CSS und Menü, nicht in der Sitemap).
- `nachfolge.html` und `en-succession.html`: Verwaltung nach Erbschaft oder Eigentümerwechsel.
- `hausverwaltung-verkaufen.html` und `en-sell-your-company.html`: für Verwalter, die ihr Unternehmen abgeben wollen. Eigener Kontaktblock.
- `ueber-uns.html` und `en-about.html`: Einleitung, Team-Block ohne Fotos (zwei Gründer, zwei Teammitglieder, Anker `#team`), Kennzahlen, Hinweis zum Wechsel, Abschnitt „Vor Ort" mit Zwei-Klick-Karte (`assets/map.js`) und Kontaktabschluss.
- `wechsel.html` und `en-switch.html`: fünf Schritte des Verwaltungswechsels und fünf Fragen mit Antworten. Die Antworten stehen wortgleich im `FAQPage`-Block im Kopf.
- `mieter.html` und `en-tenants.html`: Mieterservice mit eigenem Anliegen und Objektadresse.
- `mieterportal.html` und `en-portal.html`: ausdrücklich gekennzeichneter Ausblick auf das geplante Portal, ohne Login oder Datenerfassung.
- `reporting.html` und `en-reporting.html`: Eigentümer-Update und animierte Reporting-Illustration, ausschließlich Beispieldaten.
- `sanierung.html` und `en-renovation.html`: energetische Sanierung mit dem interaktiven Rechenbeispiel (`assets/energy-model.js`, `assets/experience.js`).
- `baubetreuung.html` und `en-construction-support.html`: Baubetreuung.
- Footer aller Seiten: helle Fläche mit Bildmarke, Anschrift, Telefon, E-Mail, IHK-Siegel und drei Linkspalten, darunter die gezeichnete Berliner Stadtansicht `assets/footer-berlin.svg`. Die Zeichnung ist eine eigene, frei erfundene Ansicht und entsteht vollständig aus `_tools/stadt.py`; der Footer-Block wurde mit `_tools/einmal/fussbereich.py` eingesetzt (wiederholbar, erhält je Seite den Bildnachweis). Der Bildnachweis steht ab 801 Pixeln links unter dem Leitsatz, die Copyright-Zeile unter der Zeichnung. Ab 1441 Pixeln wächst die Zeichnung nicht über 1440 × 480 Pixel und läuft an den Rändern in den Papierton aus. Kontaktdaten stehen nicht im Footer, das IHK-Siegel nur auf Startseiten und Über uns (Inhaberentscheid, siehe PLATZHALTER.md); dort steht am Seitenende auch die Mieterservice-Pille, ohne etwas zu verdecken. Die Stile stehen in `site.css`.
- Durchsichtige Kopfzeile: Jede Seite, deren erster Abschnitt in `<main>` das Attribut `data-hero` trägt, bekommt über diesem Abschnitt eine durchsichtige Kopfzeile mit weißer Schrift (Klasse `is-clear`, gesetzt von `site.js`; Regeln im Kopfzeilen-Teil von `site.css`). Der Abschnitt beginnt dann unter der Kopfzeile; zusätzlicher Abstand oben über `--hero-space`. `data-hero` gehört nur an einen Abschnitt mit dunklem Foto oder dunkler Fläche. Heute tragen es die beiden Startseiten und die 16 Leistungsseiten; die übrigen Seiten haben einen Titelbereich auf Papierton (`.page-intro`), weil es für sie keine eigenen Fotos gibt.
- `assets/site.css` und `assets/site.js`: gemeinsame Gestaltung und Interaktionen. `assets/pages.css`: Layout der Unterseiten. `assets/refined-pages.css`: visuelle Verfeinerung der Unterseiten, wird nach `pages.css` geladen.
- `assets/draft.js`: gemeinsames Modul für alle E-Mail-Entwürfe (Fragebogen, Kurzformular, Mieterformular) und für die Vorauswahl über `?type=`.
- `assets/services.js`: Slideshow der Leistungsseiten mit Pfeiltasten, Touch-Gesten und inaktiven Folien außerhalb der Tab-Reihenfolge. Kein automatisches Weiterblättern.
- `assets/icons.svg`: ausgewählte Lucide-Icons und die PANI-Bildmarke; Lizenz in `assets/Lucide-LICENSE.txt`. `assets/nav-house.svg`: Hausgrafik des Menüs, erzeugt aus `_illus/kit.html`.
- `assets/fonts/`: lokal bereitgestellte Fraunces- und IBM-Plex-Schriften mit Lizenzdateien.

Stylesheets, Skripte und Symbol-Dateien tragen eine Version (`?v=`), die `build.py` aus dem Dateiinhalt bildet. Sie wird nie von Hand gesetzt.

## Begriffe

| Deutsch | Englisch |
|---|---|
| WEG-Verwaltung, Eigentümergemeinschaft (WEG) | WEG management, owners' association (WEG) |
| Miethausverwaltung, Miethaus (nie mit Fugen-s) | Rental building management, rental buildings |
| Sondereigentumsverwaltung (SEV), einzelne Wohnung | Individual apartment management (SEV); „unit" nur als Zähleinheit |
| Zinshausverwaltung, Zinshäuser & Investoren | Zinshaus management, Zinshaus & investors |
| Bestandshalter, Bestand, mehrere Häuser | long-term holders, portfolio, several buildings |
| Energetische Sanierung | Energy renovation |
| Baubetreuung | Construction support |
| Nachfolge (nur die Eigentümerseite) | Succession |
| Hausverwaltung verkaufen | Sell your property management firm |

## Kontakt

Alle Seiten haben einen grünen Kontakt-Button in der Kopfzeile, der zum Kontaktbereich der Startseite führt. Alle Anfrage-Knöpfe im Inhalt heißen „Betreuung anfragen" beziehungsweise „Request management" und führen zum Fragebogen, wo sinnvoll mit Vorauswahl. Der Mieterservice-Zugang führt direkt zu `mieter.html` beziehungsweise `en-tenants.html`: mobil als feste Leiste am unteren Bildschirmrand, ab 801 px als schwebende Pille rechts unten. Solange ein Formular im Bild ist, tritt die Pille zurück.

Die bestätigte Adresse lautet `info@pani-hv.de`. Fragebogen und Formulare bereiten nur einen E-Mail-Entwurf vor: Die Seite versucht, ihn im E-Mail-Programm zu öffnen, zeigt den Text zusätzlich an und bietet „Text kopieren" für Webmail. Sehr lange Texte werden nicht in die Adresse gepackt, sondern nur zum Kopieren angeboten. Erst der Nutzer sendet die E-Mail. Es gibt weder einen Versanddienst noch eine serverseitige Speicherung. Direkte E-Mail-Links funktionieren auch ohne JavaScript.

Ein direkter Formularversand benötigt später einen bestätigten Empfangsdienst. Dafür müssen Versand, Fehlermeldungen, Datenschutzbeschreibung und Tests gemeinsam angepasst werden. Zugangsdaten gehören niemals in die statischen HTML- oder JavaScript-Dateien.

## Prüfen

```sh
node --test tests/*.test.cjs
node _tools/linkcheck.cjs
python _tools/build.py --check
```

- `tests/draft.test.cjs`, `tests/contact.test.cjs`, `tests/enquiry.test.cjs`: Entwurf, Formulare und Fragebogen, auch mit kaputten Parametern.
- `tests/energy.test.cjs`: Rechenmodell der Sanierung.
- `tests/site.test.cjs`: der ganze Bestand. Links und Anker, vorhandene und verwaiste Dateien, Sitemap, Sprachverweise, Versionen, Kopf-Block, Titel und Descriptions, strukturierte Daten, gleiche Struktur in Deutsch und Englisch, Weiterleitungsseiten, keine langen Gedankenstriche, keine Personenfotos der Gründer. Der Inhalt der vier Rechtsseiten ist per Prüfsumme eingefroren: Nach einer bewussten Änderung an Impressum oder Datenschutz die Konstante `LEGAL_MAIN_SHA256` im Test anpassen, der neue Wert steht in der Fehlermeldung.

Zusätzlich vor Veröffentlichung: Seiten auf Desktop und Mobil ansehen (`node _tools/mobile-audit.cjs`), Sprachwechsel und Entwürfe ausprobieren. Offene Unternehmensangaben stehen in `PLATZHALTER.md`.

Startseite: Titelbild bei 390, 768, 1440 und 1920 Pixeln ansehen, den Auftakt einmal mit und einmal ohne reduzierte Bewegung laden und prüfen, dass die Kopfzeile nach dem Titelbild weiß wird. Dann alle drei Verwaltungsformen per Klick und Pfeiltasten prüfen. WEG hebt Gemeinschaftseigentum hervor, Miethaus beleuchtet alle Fenster, Sondereigentum markiert eine Wohnung. Bildunterschrift, Leistungstext und Anfrage-Knopf müssen zur Auswahl passen. Bei 320, 390, 768, 1280 und 1600 Pixeln auf Überläufe, vollständige Hausdarstellung und unveränderte Höhe beim Wechsel achten.

Für die Leistungsübersicht außerdem alle Detailziele je Sprache und den Rückweg über die Brotkrumennavigation prüfen. Die Slideshow per Pfeilen, Punkten, Tastatur und Wischgeste bedienen; auch schnelle Wechsel sowie reduzierte Bewegung prüfen. Ohne JavaScript stehen alle vier Anforderungen untereinander mit erreichbaren Links.

## Sanierungsbeispiel

Das Modell verwendet frei gewählte Kennwerte innerhalb der [offiziellen Effizienzklassengrenzen in Anlage 10](https://www.gesetze-im-internet.de/geg/anlage_10.html), keine typischen oder garantierten Sanierungsergebnisse. Ausgangspunkt: F mit 180 kWh/(m²a), 100 m² Gebäudenutzfläche (nicht Wohnfläche), angenommene 0,13 €/kWh. Kosten werden auf zehn Euro gerundet. C ergibt 87 kWh/(m²a), rund 52 Prozent und 1.210 Euro rechnerische Ersparnis. H und G sind keine auswählbaren Sanierungsziele; F stellt den unveränderten Bestand dar. A+ ist enthalten.

Keine Energieberatung, Wirtschaftlichkeitsrechnung oder Einspargarantie. Investitionen, Förderungen, Nutzungsverhalten und Wetter fehlen im Modell. Eine proportionale CO₂-Abnahme setzt denselben Energieträger und Emissionsfaktor voraus. Deshalb wird die Prozentanzeige nur als Energie-Einsparung bezeichnet. Fachlicher Hintergrund: [Verbraucherzentrale zum Energieausweis](https://www.verbraucherzentrale.de/wissen/energie/energetische-sanierung/energieausweis-was-sagt-dieser-steckbrief-fuer-wohngebaeude-aus-24074).

## Bilder

Die Startseite zeigt ein eigens erstelltes, gerendertes Hausmodell (`assets/haus-*.webp`), kein behauptetes Referenzobjekt. Es liegt in vier Bildern übereinander: das blasse Haus, das Haus in Sonne und Farbe, die erleuchteten Fenster und die einzelne Wohnung; die Auswahl der Verwaltungsart schaltet sie rein über CSS. Die Bilder und der Block in `index.html`, `en.html` und `home.css` entstehen mit `_tools/einmal/haus3d.py` aus Renderings, die nicht im Repository liegen. Dasselbe Modell steht in weiteren Formen und Fassadenfarben (`assets/bau-*.webp`: einzelnes Haus, Haus mit Seitenflügel, Vorder- und Hinterhaus, große Anlage, drei Häuser, Haus mit Gerüst) im Fragebogen und auf den Leistungsseiten; dort setzt `_tools/einmal/haeuser3d.py` sie ein. Dasselbe Werkzeug setzt die übrigen Karten des Fragebogens (`assets/karte-*.webp`) aus dem Haus und gerenderten Requisiten zusammen: Figuren, Papiere, Schlüssel, Kalender, Berlin-Karten. Personenfotos gibt es auf der Website nicht.

Das Titelbild der Startseite nutzt das Foto der Miethaus-Seite (`miethaus-jugendstil-bleibtreustrasse`); der sichtbare Nachweis steht im Footer der Startseiten. Ein eigener Querformat-Zuschnitt aus dem großen Original wäre leichter als die vorhandene Variante.

Die Stadtansicht der Oderberger Straße dient nur noch als Vorschaubild für geteilte Links. Quelle: [Franz Richter / Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Oderberger_Stra%C3%9Fe_1941.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), vorhandener Ausschnitt. Der sichtbare Nachweis steht im Footer der Zinshaus-Seiten. Quellen und Lizenzen der weiteren Bilder sind auf den jeweiligen Unterseiten dokumentiert.

Die acht Fotos der Leistungsseiten stammen von Wikimedia Commons und liegen als WebP-Varianten mit Breitenangabe im Dateinamen vor (480 bis 1920 Pixel, die Querformate bis 2560), dazu je ein JPEG mit 1280 Pixeln Breite als Rückfall. Die großen Originale liegen nicht im Repository. Neue Varianten erzeugt `python _tools/varianten.py <original> <stamm> <breiten> [zuschnitt]` (Pillow, Qualität 80). Bildqualität hat Vorrang vor einer starren Dateigrößengrenze. Dateien in `assets/`, auf die nichts mehr verweist, meldet der Test als verwaist; sie werden gelöscht, nicht aufgehoben. Die Titelbilder der Leistungsseiten liegen unter der durchsichtigen Kopfzeile (`data-hero`, siehe Aufbau). Ab 1101 Pixeln Breite sind sie 78 Prozent der Fensterhöhe hoch (560 bis 880 Pixel; ist der Text höher, wächst der Bereich mit), Titel, Einleitung und Anfrage-Knopf stehen auf dem Foto. Schmaler ist das Foto 380 bis 560 Pixel hoch (auf „Hausverwaltung verkaufen“ 340 bis 480) und trägt nur Brotkrumen und Titel; Einleitung, Knopf und Bildhinweis („Berliner Altbau, kein Referenzobjekt“) folgen darunter auf Weiß. Die Tönung des Fotos ist leicht; hinter Titel und Einleitung liegt ab 1101 Pixeln eine weiche, grün getönte Fläche, damit der Text überall mindestens 4,5:1 erreicht. Der sichtbare Ausschnitt folgt `object-position` am Bild. Der Bildnachweis steht im Footer der jeweiligen Seite und beginnt mit „Foto:“.

Unter `assets/social/` liegen sieben 1200 × 630 Pixel große Ableitungen der Stadtansichten für geteilte Links. Alle Seiten außer den Weiterleitungsseiten und der Fehlerseite tragen Open-Graph-Angaben.

Das IHK-Siegel wird als `assets/ihk-26a-weg-siegel-388.png` ausgeliefert; das große Original liegt in `_illus/quellen/`.

Quellen und Lizenzen der Fotos (der sichtbare Nachweis steht jeweils im Footer der Seite):

| Datei | Seite | Urheber | Lizenz | Original |
|---|---|---|---|---|
| `weg-hauseingang-portal` | WEG | Joe Mabel | CC BY-SA 4.0 | [Bleibtreustraße 14](https://commons.wikimedia.org/wiki/File:Berlin_-_Bleibtreustra%C3%9Fe_14_-_01.jpg) |
| `miethaus-jugendstil-bleibtreustrasse` | Miethaus | Peter Kuley (Fridolin freudenfett) | CC BY-SA 3.0 | [Bleibtreustraße 20](https://commons.wikimedia.org/wiki/File:Charlottenburg_Bleibtreustra%C3%9Fe_20.jpg), unterer Rand beschnitten |
| `verkaufen-altbau-carmerstrasse` | Hausverwaltung verkaufen | Fred Romero | CC BY 2.0 | [Carmerstraße 2](https://commons.wikimedia.org/wiki/File:Berlin_-_Mietshaus_Carmerstra%C3%9Fe_2.jpg) |
| `sondereigentum-fenster-balkon` | Sondereigentum | GFreihalter | CC BY-SA 4.0 | [Goethestraße 81](https://commons.wikimedia.org/wiki/File:Berlin-Charlottenburg_Goethestra%C3%9Fe_81_Fenster_489.jpg) |
| `zinshaus-gruenderzeit-fassade` | Zinshaus | Jörg Zägel | CC BY-SA 3.0 | [Inselstraße 12](https://commons.wikimedia.org/wiki/File:Berlin,_Mitte,_Inselstrasse_12,_Mietshaus_06.jpg) |
| `nachfolge-altbau-treppenhaus` | Nachfolge | Bodo Kubrak | CC0 | [Meinekestraße 25](https://commons.wikimedia.org/wiki/File:Meinekestra%C3%9Fe_25_Treppenhaus_(Berlin-Charlottenburg).JPG) |
| `baubetreuung-geruest-altbau` | Baubetreuung, Leistungsübersicht | Singlespeedfahrer | CC0 | [Stuttgarter Platz 17](https://commons.wikimedia.org/wiki/File:Happygolucky_Hotel_%2B_Hostel_am_Stuttgarter_Platz_17_Berlin-Charlottenburg_02.jpg), unterer Rand beschnitten |
| `sanierung-geruest-wohnhaus` | Sanierung, Leistungsübersicht | Gregory Varnum | CC BY-SA 4.0 | [Berlin, April 2018](https://commons.wikimedia.org/wiki/File:Berlin_-_April_2018_(9860).jpg), Ausschnitt im Querformat |

Die drei Motive für Sondereigentum, Baubetreuung und Sanierung sind seit Dezember 2026 neu; die Umstellung der Bildblöcke steht in `_tools/einmal/titelbilder.py`, der Titelbereich der Sanierungsseite in `_tools/einmal/feinschliff.py`, das Miethaus-Foto und der Titelbereich der Seite „Hausverwaltung verkaufen“ in `_tools/einmal/abschluss.py`.
