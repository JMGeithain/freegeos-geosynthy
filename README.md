# GeoSynthy für FreeGEOS

**Version 1.1.5 (2. Januar 2027):** F1 öffnet wieder die Hilfe (vorher passierte nichts). Die Taste geht jetzt über denselben Weg wie das Fragezeichen in der Titelleiste (`MSG_META_BRING_UP_HELP`) statt über `HelpSendHelpNotification()`.

**Version 1.1.4 (29. Dezember 2026):** Aus dem Ansicht-Menü sind „Fenster normal“ und „Fenster groß“ entfernt; die Fenstergröße stellt man nur noch frei am Fenster ein (ziehen oder maximieren/bildschirmfüllend, Bedienfeld wächst mit). Ansicht enthält nur noch 16 Farben / Echtfarben. Sonst wie 1.1.3.

**Version 1.1.3 (29. Dezember 2026):** Info-Logo mit `GSEndString()` beendet (keine Schraffur/Diagonale mehr beim erneuten Info-Öffnen). Fenster frei skalierbar und maximierbar/bildschirmfüllend: Regler, Tasten und Beschriftungen wachsen gemeinsam mit, Seitenverhältnis bleibt (schwarze Ränder statt Verzerrung), Mausbedienung in jeder Größe. Klang unverändert.

**Version 1.1.2 (28. Dezember 2026):** Im Info-Fenster steht jetzt zusätzlich „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“. Sonst unverändert gegenüber 1.1.1.

Analoger Synthesizer für FreeGEOS (PC/GEOS 2.x und neuer) nach dem Vorbild
der klassischen Kompakt-Synthesizer der Siebziger – schwarze Frontplatte mit
Holzwangen, silberne Drehregler, orange und blaue Wippschalter, darunter
eine Tastatur mit drei Oktaven, Tonhöhen- und Modulationsrad.

![Bedienfeld](bilder/bedienfeld.png)

*(Bild aus dem Prüfstand; in FreeGEOS mit der URW-Sans-Schrift)*

**Fenstergröße:** frei ziehen oder maximieren (bildschirmfüllend) – Regler, Tasten und Beschriftungen wachsen gemeinsam mit, das Seitenverhältnis bleibt. [Bild der großen Ansicht](bilder/bedienfeld-gross.png)

## Installation

`geosynth.geo` (oder die Fehlerprüf-Version `geosynthec.geo`) aus dem
Download *geosynthy-geo* unter Actions → *Bauen* in den
Ordner `WORLD` der FreeGEOS-Installation kopieren und im GeoManager
**GeoSynthy** öffnen. Für den richtigen Klang braucht FreeGEOS eine
Soundkarte mit Sample-Wiedergabe (in DOSBox: Sound Blaster 16) und genug
Rechenzeit (DOSBox `cycles=max` oder ein hoher fester Wert).

## Bedienfeld

| Abschnitt | Regler und Schalter |
|---|---|
| **Steuerung** | Stimmung (±2 Halbtöne), Lautstärke, Gleiten (Portamento), Mod.-Mix (Oszillator 3 ↔ Rauschen); Schalter Osz.-Mod. (Modulation auf die Tonhöhe) und Osz. 3 Tast. (Oszillator 3 folgt der Tastatur – aus: als LFO) |
| **Oszillatoren** | je Oszillator Lage (LO, 32′, 16′, 8′, 4′, 2′) und Wellenform (Dreieck, Haifisch, Säge, Rechteck, breiter und schmaler Puls; Oszillator 3 mit fallender Säge statt Haifisch); Oszillator 2 und 3 mit Frequenz ±7 Halbtöne |
| **Mischer** | Pegel und Schalter für Oszillator 1–3 und Rauschen, Weiß/Rosa |
| **Klangformung** | Tiefpassfilter 24 dB/Oktave: Frequenz, Resonanz (bis zur Eigenschwingung), Kontur; Filterkurve und Lautstärkekurve je mit Anstieg, Abfall, Halten; Schalter Filter-Mod. und Tastatur-Verfolgung 1 und 2 (⅓, ⅔, beide = voll) |
| **links** | Gleiten an/aus, Ausklang (Taste los = Abfall-Zeit, sonst kurz), Tonhöhenrad (±2 Halbtöne, federt zurück), Modulationsrad |

**Maus:** Drehregler mit gedrückter Taste nach oben/unten ziehen. Lage und
Wellenform rasten ein; ein Klick ohne Ziehen schaltet eine Stufe weiter.
Schalter anklicken. Auf der Tastatur kann man mit gedrückter Maustaste über
die Tasten gleiten.

**Computertastatur** (wie bei vielen Software-Synthesizern):
untere Reihe `Y S X D C V G B H N J M , L . Ö -` = c … e′,
obere Reihe `Q 2 W 3 E R 5 T 6 Z 7 U I 9 O 0 P Ü` = c′ … f″.
Pfeil links/rechts = Oktave, Esc = alle Töne aus, F1 = Hilfe.

**Bedienleiste:** *Klang* (13 Klänge und 4 eigene Speicher), *Oktave*,
*Echo* (aus, kurz, lang) und *Ton halten*.

**Menü Klang:** *Klang speichern* in Speicher 1–4; Ausgabe über die
*Soundkarte* oder – ohne Soundkarte – *FM-Synthesizer / PC-Lautsprecher*
(dann nur ein einfacher Ton ohne Filter). **Ansicht:** 16 Farben oder Echtfarben.

Alle Reglerstellungen, die Speicher, Oktave und Echo stehen beim nächsten
Start wieder da (Klänge in `USERDATA\GEOSYNTH.DAT`, alles andere in `GEOS.INI` unter `[GeoSynthy]`).

## Klänge

Grundklang, Fetter Bass, Funk-Bass, Solo, Vibrato-Solo, Bläser, Flöte,
Glocke, Wind, Sirene, Raumschiff, Fläche, Zwitscher-Bass – zum Anhören als
WAV in `tools/klaenge` (vom Prüfstand gerechnet, genau wie in FreeGEOS).

## Technik

- **Klangerzeugung im Prozess-Thread:** je 32 Abtastwerte (2,9 ms) werden
  Gleiten, Modulation, Hüllkurven und Filterfrequenz neu berechnet, dann
  die Abtastwerte: drei Oszillatoren (32-Bit-Phase, Wellentabellen mit
  256 Werten), Rauschen (16-Bit-Schieberegister, rosa über Tiefpass),
  Mischer, vier Tiefpassstufen mit Rückkopplung (Resonanz), Verstärker,
  Echo. Ausgabe 8 Bit, 11025 Hz über `SoundPlayToSampleStream`.
- **Nur Ganzzahlen:** Tonhöhe in 1/64 Halbton, Filter in Q15,
  Hüllkurven in Q16. Tabellen (Tonhöhe, Filterbeiwert je Viertel-Halbton,
  Hüllkurvenzeiten 1 ms … 28 s) erzeugt `tools/gen_data.py` nach
  `GeoSynth/sdata.goh`.
- **Zeitsteuerung:** der Prozess rechnet immer nur ~70 ms der Uhr voraus
  (`TimerGetCount()`), damit eine Taste sofort klingt; reißt der Strom ab,
  wird neu angesetzt. Nach 3 s Stille wird der Sample-Stream geschlossen.
- **Einfach-Anschlag wie beim Original:** solange eine Taste gehalten wird,
  setzen neue Töne die Hüllkurven nicht neu an (gebundenes Spiel, Gleiten);
  die zuletzt gedrückte Taste klingt.
- Das Bedienfeld (UI-Thread) zeichnet mit GEOS-Funktionen; beim Drehen wird
  nur der Regler neu gezeichnet.
- „Info über GeoSynthy“ im Menü Datei mit Möllerjaner-Logo. Hilfe als eigene
  FreeGEOS-Hilfe „GeoSynthy Hilfe“, Quelle in `hilfe/geosynthy.txt`.
- Quelltext im GEOS-Zeichensatz in ASCII-Schreibweise; alle Texte des
  Bedienfelds liegen in `StringsUI` (ResEdit).
- Programmsymbol von `tools/make_icon.py`; das große Symbol liegt als
  `icon/geosynthy-64x40.pcx` für den Icon-Editor bereit.
- Kennung `SYNT`, Hersteller-ID 16506.

## Bauen

GitHub baut bei jedem Hochladen automatisch (Actions → *Bauen*, die
`.geo`-Dateien liegen dort als Download). Von Hand mit dem FreeGEOS-SDK:

```
copy GeoSynth %LOCAL_ROOT%\Appl\GeoSynth
cd %LOCAL_ROOT%\Appl\GeoSynth
mkmf
pmake depend
pmake                (geosynthec.geo)
pmake geosynth.geo   (normale Version)
```

## Prüfstand

`test/` übersetzt den C-Teil mit gcc gegen nachgebildete GEOS-Funktionen,
misst Tonhöhen (A4 = 440 Hz in allen Lagen), Vorlauf und Ausklang, Gleiten,
Pegel und Übersteuerung aller Klänge, Resonanz und Echo, prüft Tastatur und
Maus und malt das Bedienfeld als PNG (`test/out`, dort auch die WAVs):

```
cd test
python3 mkharness.py && gcc -o harness main.c -lm && mkdir -p out && ./harness && python3 render.py
```

## Änderungen

- 1.1.1: Variablennamen-Runde: sprechende Namen im eigenen Code (Schwerpunkt
  `RenderChunk`), Verhalten und Klang unverändert (Prüfstand-WAVs bytegleich).
- 1.1: Der letzte Klang und die vier Klangspeicher stehen nicht mehr in der `GEOS.INI`, sondern in `USERDATA\GEOSYNTH.DAT`. Die
  `GEOS.INI` darf höchstens 25 000 Bytes groß werden, sonst startet FreeGEOS nicht.
  Alte Einträge ziehen beim ersten Start von selbst um.

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0
