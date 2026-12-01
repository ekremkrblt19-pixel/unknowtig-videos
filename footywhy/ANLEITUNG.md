# footywhy – täglicher Durchlauf: 5 Fußball-Fakten-Videos

Kanal: TikTok **@footywhy** (englisch). Jeden Tag **5 Videos**, Stil wie das Beispiel `beispiele/telstar` („Why is the classic football black and white?“).
Die Videos werden **nicht gepostet**, sondern dem Nutzer im Chat geschickt (SendUserFile). Er postet selbst.

Dieser Durchlauf läuft unbeaufsichtigt: keine Rückfragen, selbst entscheiden, alles in `log.md` festhalten.
Nie ein ungeprüftes oder fehlerhaftes Video schicken. Klappt eins nicht, die anderen trotzdem liefern und den Fehler melden.

## 0. Vorbereitung
1. Repo `ekremkrblt19-pixel/unknowtig-videos` mit Push-Rechten anhängen (add_repo, access "push") und klonen. Alles Folgende passiert im Ordner `footywhy/`.
2. Prüfen: `ffmpeg -version`, `python3 -c "import PIL, numpy, requests"` (fehlt etwas: `pip install --break-system-packages pillow numpy requests`).
3. Den ElevenLabs-Schlüssel aus dem Auftrag nur als Umgebungsvariable `XI_KEY` setzen. **Nie** in Dateien, Commits, Logs oder Nachrichten schreiben.

## 1. Themen wählen
- Aus `themen.md` die **ersten 5 offenen** Themen (`- [ ]`) nehmen.
- Sind weniger als 10 offen: 15 neue, ehrliche „Why …?“-Themen ergänzen (Regeln, Geschichte, Physik, Clubnamen, Trikots, Stadien, Turniere).
- Ordner je Video: `arbeit/JJJJ-MM-TT-N-kurzer-slug/` (N = 1–5).

## 2. Recherche (Pflicht)
- Pro Thema mindestens **2 Web-Suchen**, seriöse Quellen (Wikipedia, FIFA/IFAB, UEFA, Clubseiten, große Medien). Jede Zahl, jedes Jahr, jeder Name im Skript muss belegt sein.
- Ist ein Fakt nicht sicher belegbar: Thema als `- [~] … (übersprungen: Grund)` markieren und das nächste nehmen.
- Keine Gerüchte über lebende Spieler, keine Politik, keine Liedtexte (auch keine einzelne Zeile).

## 3. Skript (`scenes.json`)
- Englisch, **80–120 Wörter**, **6–8 Szenen**, ein Kerngedanke pro Szene, kurze Sätze.
- Szene 1 = Hook in den ersten 2 Sekunden: die „Why …?“-Frage + überraschender Nachsatz.
- Szene 2 hält die Spannung (falsche naheliegende Erklärung entkräften oder „It's not what you think“).
- Bester Fakt/Twist kurz vor Schluss.
- Letzte Szene immer: kurze Frage an die Zuschauer + „Follow for more.“ + Schlusssatz **„Now you know why.“**
- Format: `[{"id": 1, "text": "..."}, ...]`

## 4. Bilder (`scenes.py`)
- Vorlage: `beispiele/telstar/scenes.py` (das Beispiel endet noch mit dem alten Satz „Unnecessarily good to know“ – neue Videos enden mit „Now you know why.“). Kopf: `from core import *` und `from lib import *`.
- `core.py`: Hintergrund, 3D-Ball-Shader (`paste_ball`, `sphere` mit kind `telstar` / `old` / `earth`), Fernseher (`tv`, `pitch`), Text (`text`, `pill`), Easing (`ease`, `back`, `seg`), `BD(im)` zum Zeichnen mit Transparenz.
- `lib.py`: Spielerfigur (`player`, `seated`), Karten (`offer_card`, `stars`, `star`), Handy (`phone`), Zuschauer (`crowd`), Anzeigetafel (`scoreboard`), Tor (`goal_frame`), Pokal (`trophy`), Konfetti (`confetti`), Geld (`money`).
- Jede Szene ist eine Funktion `f(im, t, D, ctx)`; `SCENES = [...]`, `KEYWORDS = {szenen_id: {"wort": "name"}}` → `ctx["name"]` = Startzeit des gesprochenen Wortes (für Einblendungen genau zum Wort).
- Layout (1080×1920): Titel bei y 280–500, Inhalt bei y 550–1320, ab y 1380 nur Untertitel + Watermark (kommen automatisch). Seitenränder ≥ 60 px.
- In jeder Szene bewegt sich etwas. Immer mit Easing einblenden. **Kein Flackern:** nichts darf zwischen zwei Frames verschwinden/auftauchen, außer gewollt beim Wort.
- Keine Vereinswappen, Logos, echten Fotos oder Gesichter echter Personen. Clubnamen als Text und Vereinsfarben sind ok. Ideen passend zum Thema bauen (z. B. Karten, Kanone für Arsenal, Rasenmäher-Streifen, Kurvenflug des Balls mit Pfeil).

## 5. Bauen und prüfen
```bash
cd footywhy
python3 engine/build.py arbeit/<ordner> tts       # Stimme (Brian) + Wort-Zeitstempel
python3 engine/build.py arbeit/<ordner> preview   # sheet.png → mit Read ansehen, Fehler beheben
python3 engine/build.py arbeit/<ordner> render    # video.mp4 mit @footywhy-Watermark
ffmpeg -y -loglevel error -i arbeit/<ordner>/video.mp4 -vf "fps=0.5,scale=270:480,tile=8x3" -frames:v 1 arbeit/<ordner>/check.png
ffprobe -v error -show_entries stream=codec_type,width,height,duration -of compact arbeit/<ordner>/video.mp4
```
- `check.png` mit Read ansehen: Text abgeschnitten/überlappend? Passt Bild zur Aussage? Leere Frames? → betroffene Szenen fixen, neu rendern, neu prüfen.
- Muss sein: 1080×1920, Audio vorhanden, 25–60 Sekunden.

## 6. Liefern
- Alle fertigen Videos mit **SendUserFile** schicken (eine Datei pro Video, Dateiname `footywhy_JJJJ-MM-TT_N.mp4`, vorher umbenennen/kopieren).
- Danach eine **SendUserMessage** mit je Video: Titel, Caption (1 Satz + Emoji) und 4–5 Hashtags (#football #soccer #didyouknow #footballfacts + 1 themenspezifischer).
- Caption auch als `caption.txt` in den Video-Ordner.

## 7. Aufräumen und committen
- `themen.md`: erledigte Themen abhaken (`- [x] … – Datum`).
- `log.md`: pro Video eine Zeile `Datum | N | Titel | Länge | Quellen-URLs | ok/Fehler`.
- Nur Text committen (scenes.json, scenes.py, caption.txt, themen.md, log.md). **Keine** mp3/wav/mp4 (siehe .gitignore).
- `git add -A && git commit -m "footywhy: 5 Videos JJJJ-MM-TT" && git -c push.negotiate=true push`

## 8. Abschluss
Kurze Push-Benachrichtigung: „5 neue footywhy-Videos fertig: <Titel 1>, …“ oder was schiefging.
