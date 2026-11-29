# Täglicher Durchlauf: ein 3D-Erklärvideo für „Unnötig gut zu wissen“

Kanal: TikTok @unknowtig, Instagram @unknowtig_. Ein Video pro Tag, Veröffentlichung **18:00 Uhr (Europe/Berlin)** am selben Tag.
Stil: humorvoll, deutsch, 40–55 Sekunden, Hochformat 1080×1920, Abschluss immer „Unnötig gut zu wissen.“ (kommt automatisch).

Dieser Durchlauf läuft unbeaufsichtigt. Keine Rückfragen stellen, sondern entscheiden und im Log festhalten.
Nie ein kaputtes oder ungeprüftes Video posten. Im Zweifel nicht posten und das im Log + per Push-Benachrichtigung melden.

## 0. Vorbereitung
1. Repo klonen/aktualisieren: `ekremkrblt19-pixel/unknowtig-videos` (Push-Rechte über add_repo).
2. PC prüfen: `mcp__remote-devices__Blender__execute_blender_code` mit
   `import urllib.request; exec(urllib.request.urlopen("https://raw.githubusercontent.com/ekremkrblt19-pixel/unknowtig-videos/main/tools/pc_render.py").read().decode()); result = {"key_ok": len(read_key()) > 20}`
   - Antwortet Blender nicht: alle 10 Minuten erneut versuchen, höchstens 6×. Danach abbrechen, Log-Eintrag „PC nicht erreichbar“, Push-Benachrichtigung, kein Post.
3. Schlüssel holen: `result = {"k": read_key()}` → nur als Umgebungsvariable `ELEVEN_KEY` verwenden, nie in Dateien, Commits oder Logs schreiben.

## 1. Thema wählen
- `themen.md`: das erste Thema mit `- [ ]` nehmen. Ist die Liste leer: 10 neue, passende Themen ergänzen (Natur, Körper, Alltag, Mythen-Check), dann das erste nehmen.
- Slug: `JJJJ-MM-TT-kurzer-titel` (heutiges Datum, nur a–z, 0–9, Bindestriche; ä→ae usw.).

## 2. Recherche (Pflicht)
- Mindestens 3 Web-Suchen, seriöse Quellen (Wikipedia, Universitäten, Fachmagazine). Jede Zahl und Behauptung im Skript muss belegt sein.
- Keine Gesundheits-/Medizinratschläge, keine Politik, keine realen Personen. Bei umstrittenen Antworten das so sagen („Forscher streiten noch“).
- Quellen-URLs in `plan.json` → `quellen` eintragen.

## 3. Skript + Plan
Datei `arbeit/<slug>/plan.json` nach dem Muster `beispiele/himmel/plan.json`:
- 6–8 Szenen, zusammen 100–140 Wörter. Szene 1 = Hook in Frageform, letzte Szene = Pointe oder Aufforderung („Achte mal drauf!“, „Probier's aus!“).
- Pro Szene genau eine Aussage; `head` = 1–3 Wörter in GROSSBUCHSTABEN.
- Text ohne einzelne Sonderzeichen-Wörter (kein freistehendes „&“, „=“, „%“; Zahlen ausschreiben, wenn sie gesprochen komisch klingen).
- `labels`: kurze Beschriftungen (1–4 Wörter) mit Position in Bildkoordinaten 1080×1920. Erlaubte Zone: y 440–1310 (oben Überschrift, unten Untertitel). `from`/`to` in Szenen-Sekunden.
- `caption`: Beschreibung für die Posts (2–4 Sätze, Emojis sparsam, Schluss „Unnötig gut zu wissen.“, 5–7 Hashtags inkl. #unnötiggutzuwissen).

## 4. Stimme
`ELEVEN_KEY=... python3 tools/tts.py arbeit/<slug>/plan.json arbeit/<slug>/` → `stimme.wav`, `timing.json`, gibt `DURS` aus.
(Bricht ab, wenn Wortanzahl ≠ Zeitspannen: Text vereinfachen und neu.)

## 5. 3D-Szenen bauen
Datei `arbeit/<slug>/szenen3d.py` nach dem Muster `beispiele/himmel/szenen3d.py`:
```python
import os, math
DURS = [...]   # aus tts.py
exec(open(os.environ.get("LIB3D", "tools/lib3d.py"), encoding="utf-8").read())
# ... je Szene i: Objekte an SLOT(i), camera(i, ...), Animation mit F(i, sekunde)
run()
```
**Mehr Bewegung (Pflicht):** Videos sollen lebendig wirken, nicht wie Standbilder mit Kamerafahrt.
- In jeder Szene mindestens **zwei** bewegte Dinge, und spätestens alle **2 Sekunden** passiert etwas Neues (etwas taucht auf, hüpft, reagiert, die Kamera ändert die Richtung).
- Die Kamera bewegt sich in **jeder** Szene (`loc_end`, `camera_orbit`, `punch_in` bei der Kernaussage).
- Szenenwechsel ab Szene 2 mit Wischschwenk: `camera(i, ..., whip=True)` (nicht in Szene 1, sonst beginnt das Video verwischt).
- Kommt eine Figur vor, dann `figure(...)` statt `person(...)` und sie **reagiert** auf die Aussage: `wave`, `point`, `look`, `look_up`, `shrug`, `surprised`, `nod`, `jump`, `cheer`, `walk`.
- Bewegungen federnd statt mechanisch: `pop_in`/`pop_out`/`stagger` statt `pop`, `glide` statt `move` für einzelne Wege, `squash_bounce` für alles, was fällt oder hüpft.
- Effekte für Pointen: `puff` (Plopp/Aufprall), `confetti` (letzte Szene/Jubel), `particles_burst` (Funken/Licht), `shake`/`cam_shake` (Hitze, Knall, Aufregung), `pulse` (Aufmerksamkeit).
- Beispiel mit allen Bausteinen: `arbeit/test-animation/szenen3d.py`.

Neue Bausteine in `tools/lib3d.py` (alle Zeiten in Frames, `F(i, sek)` benutzen):
| Baustein | Wirkung |
|---|---|
| `pop_in(o, f0, dur=9, s=1)` / `pop_out(o, f0, dur=7)` / `stagger(objs, f0, step=3)` | Auftauchen/Verschwinden mit Überschwingen, mehrere nacheinander |
| `glide(o, f0, f1, ziel, style='BACK')` | weicher Weg mit Überschwingen am Ziel |
| `squash_bounce(o, f0, height, bounces=3)` | fällt und hüpft, quetscht sich beim Aufprall (o.location = Ruheposition) |
| `shake(o, f0, f1, amp)` / `cam_shake(cam, f0, f1)` / `pulse(o, f0)` / `turn(o, f0, f1, grad)` / `orbit(o, mitte, r, a0, a1, f0, f1)` | Zittern, Kamerawackeln, Pochen, Drehen, Kreisbahn |
| `figure(loc, mat)` → `.wave .point .cheer .shrug .surprised .look .look_up .nod .jump .walk .hide_after` | Figur mit Gelenken und Augen |
| `camera(i, loc, ziel, whip=True)` / `camera_orbit(i, mitte, radius, höhe, a0, a1)` / `punch_in(cam, f0, lens)` | Wischschwenk, Kamera kreist, schneller Zoom |
| `confetti(pos, f0)` / `puff(pos, f0)` | Konfetti, Rauch-/Plopp-Wölkchen |

Regeln (aus Erfahrung):
- Jede Szene braucht eine Kamera (`camera(i, ...)`), sonst bleibt das Bild der vorigen Szene stehen.
- Sichtbarer Bereich bei Abstand 10 und lens 35: ca. 5,8 breit × 10 hoch. Inhalt in der Mitte (z ≈ −1,8 … +2,6) halten, nichts Wichtiges ganz oben/unten (dort liegen Überschrift und Untertitel).
- Leuchtfarben mit Stärke 1–3 (`emis`), sonst werden sie weiß. Für Gegenstände `mat(...)` mit kleiner `estr`.
- Etwas muss sich in jeder Szene bewegen (Kamerafahrt `loc_end`, `grow`, `pop`, `move`, `wobble`, `spin`, `particles_burst`).
- Szenenanfang nicht schwarz: Hauptobjekt spätestens nach 0,3 s sichtbar.
- Draußen-Szenen: `use_sky([ids], elevations=[...])` + `ground()` + `person()`; Sonne steht bei +x. Für Weltall: `earth()`.
- Orte, die zwei Szenen teilen: Objekte der ersten Szene mit `hide_after(obj, RANGES[i][1])` ausblenden.
- Keine Marken, Logos, bekannten Figuren oder realen Personen modellieren.

Vorschau lokal (CPU mit Cycles – sieht fast gleich aus wie EEVEE auf dem PC, ca. 1 Min):
`LIB3D=tools/lib3d.py GPU=0 RX=180 RY=320 SAMPLES=8 MODE=test OUT=/tmp/prev TF="<Mitte und Ende jeder Szene>" python3 arbeit/<slug>/szenen3d.py`
Bilder als Kontaktbogen ansehen, Probleme beheben, bis jede Szene klar lesbar ist.

## 6. Auf dem PC rendern
1. `arbeit/<slug>/` committen und pushen (plan.json, timing.json, szenen3d.py – **keine** Audio-/Schlüsseldateien). SHA merken.
2. Blender-MCP: `exec(... pc_render.py ...); result = start("<slug>", "<sha>", RANGES_LISTE)`
   RANGES_LISTE = `[[start_frame, end_frame], ...]` je Szene (ohne Outro), wie in lib3d: `round(start*30)+1` bis `round((start+dur)*30)`.
   Standard ist EEVEE (ca. 0,3–0,7 s pro Bild, 2,5–3× schneller als Cycles, Bild fast gleich). Nur falls EEVEE einen Fehler wirft oder etwas falsch aussieht: mit `engine="CYCLES"` neu starten.
3. Alle 2–3 Minuten `result = status()` (lokal mit `sleep` warten). Dauer ca. 0,3–0,7 s pro Bild (Cycles: 1–1,8 s).
   Fehler → `log_tail` lesen, Skript korrigieren, neu pushen, neu starten (höchstens 2 Versuche).
4. Fertige Dateien holen: `mcp__remote-devices__device_stage_files` mit `C:\Users\ekrem\Documents\Videos3D\jobs\<slug>\sNN_*.mp4`,
   dann sortiert per ffmpeg-concat zu `render.mp4` verbinden.

## 7. Zusammensetzen + Prüfen (Pflicht)
- Prüfbilder: `python3 tools/compose.py plan.json timing.json render.mp4 stimme.wav out.mp4 --stills <Zeiten>` → Beschriftungs-Positionen kontrollieren und in plan.json anpassen.
- Fertig: `python3 tools/compose.py arbeit/<slug>/plan.json arbeit/<slug>/timing.json render.mp4 arbeit/<slug>/stimme.wav videos/<slug>.mp4`
- Alle 2 Sekunden ein Bild ansehen (Text abgeschnitten? Überlappungen? schwarze Bilder? passt das Bild zur Aussage?) und `ffprobe` (1080×1920, Ton vorhanden, Länge = timing).

## 8. Veröffentlichen
1. `videos/<slug>.mp4` committen + pushen. Link: `https://raw.githubusercontent.com/ekremkrblt19-pixel/unknowtig-videos/main/videos/<slug>.mp4` (vorher per `curl -sI` auf 200 prüfen).
2. Buffer (Organisation „My organization“ `6b0b6d1b751a70af3760105c`), `create_post`, `schedulingType: automatic`, `mode: customScheduled`, `dueAt: <heute>T18:00:00+01:00` (Sommerzeit: +02:00):
   - TikTok `6b0b70868541f09ecbdc8905`: `metadata.tiktok.isAiGenerated = true`
   - Instagram `6b0b6eb38541f09ecbdc59b3`: `metadata.instagram = {type: "reel", shouldShareToFeed: true, isAiGenerated: true}`
   - Text = caption aus plan.json. Asset = `{video: {url: <raw-Link>}}`.
   - Ist es schon nach 17:30: auf morgen 18:00 planen.
   - Vorher mit `list_posts` prüfen, ob für diesen Tag schon ein Post eingeplant ist. Wenn ja: den nächsten freien Tag um 18:00 nehmen (nie zwei Videos am selben Tag).

## 9. Abschluss
- `themen.md`: Thema auf `- [x]` setzen, Datum dahinter. `log.md`: eine Zeile (Datum, Thema, Status, Render-Dauer, Probleme).
- Committen + pushen.
- PC schlafen legen: Blender-MCP `exec(... pc_render.py ...); result = done()`.
- Kurze Push-Benachrichtigung: „Video <Titel> ist für 18 Uhr eingeplant.“ (oder was schiefging).
