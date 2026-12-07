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
- Keine Gesundheits-/Medizinratschläge, keine Politik, keine realen Personen.
- **⚡ Strom-/Technik-Themen** (Kanal soll langfristig Richtung Elektriker gehen): Jedes 3. Video. Die Reihenfolge in `themen.md` ist schon so gemischt – nicht überspringen. Nur **erklären, nie zum Nachmachen anleiten**: keine Anleitungen für Arbeiten an Steckdosen, Sicherungskästen, Leitungen oder Geräten am Netz. Wo es passt, ein Satz wie „Arbeiten am Stromnetz gehören in die Hände eines Elektrikers.“ Zahlen (Volt, Ampere, Ströme durch den Körper) nur aus seriösen Quellen (VDE, DGUV, Fachliteratur). Bei umstrittenen Antworten das so sagen („Forscher streiten noch“).
- Quellen-URLs in `plan.json` → `quellen` eintragen.

## 3. Skript + Plan (auf Zuschauzeit optimiert)
Ziel: Die Leute sollen bis zum Ende schauen. Fast alle entscheiden in den **ersten 1–2 Sekunden**, ob sie wegwischen.
Datei `arbeit/<slug>/plan.json` nach dem Muster `beispiele/himmel/plan.json`, `voice`, `speed`, `pause` aus `config.json` übernehmen.

**Länge und Takt**
- **25–35 Sekunden** gesprochen, also **60–85 Wörter** in **7–9 kurzen Szenen** (je 2–4 s). Lieber ein Detail weglassen als langweilen.
- Kurze Sätze, max. 12 Wörter. Keine Einleitungen („Heute erkläre ich…“), keine Füllwörter.

**Hook-Typ:** aus `hooks.md` den mit „→ NÄCHSTER“ markierten Typ nehmen und das ganze Video darauf ausrichten (Listen-Hook = Video mit 3 nummerierten Punkten, Ranking-Hook = Bewertungen mit Zahl, usw.). Nach dem Posten die Markierung in `hooks.md` weiterschieben und den Typ in `log.md` notieren.

**Szene 1 = Hook (0–2 s)** – mit `"hook": {"lines": ["Zeile 1", "Zeile 2", "Zeile 3"]}` (max. 3 Zeilen, je ≤ 24 Zeichen, Schlüsselwörter in [eckigen Klammern] → gelb leuchtend). Der Hook steht ab dem ersten Bild groß im Bild, der Sprechtext von Szene 1 ist derselbe Satz (oder fast derselbe).
Bewährte Muster (eines wählen, immer **ehrlich** – das Video muss das Versprechen einlösen):
- Widerspruch zum Alltagswissen: „Der Mond gehört gar nicht in die Nacht.“
- Direkte Du-Frage mit Lücke: „Warum ist der Himmel NICHT lila?“
- Überraschende Zahl: „Dein Körper leuchtet. Wirklich.“
- „Du machst das jeden Tag falsch“ – nur wenn wahr.
Verboten: falsche Versprechen, erfundene Fakten, Angstmache, „Ende ist krass“ ohne echtes krasses Ende.

**Spannungsbogen**
1. Hook (Neugier-Lücke öffnen).
2. Szene 2: Lücke offen halten, z. B. „Die Antwort ist nicht, was du denkst.“ oder eine falsche naheliegende Erklärung entkräften.
3. Erklärung in 3–4 schnellen Schritten, jede Szene ein neues Bild.
4. **Twist/Wow-Fakt** kurz vor Schluss (das Beste kommt spät, damit sie bleiben).
5. Letzter Satz führt **zurück zum Anfang** (Loop), damit Wiederholungen entstehen, z. B. „…und genau deshalb ist der Himmel nicht lila.“
6. **Call to Action (Pflicht):** Der allerletzte Satz der letzten Szene ist ein kurzer gesprochener CTA, direkt nach dem Loop-Satz, z. B. „Folg mir für mehr unnötiges Wissen!“ oder „Schick das jemandem, der das noch nicht weiß!“ (abwechseln). Max. 8 Wörter.
7. Keine Verabschiedung – das Outro „Unnötig gut zu wissen.“ mit eingeblendetem Folgen-Button kommt automatisch (Text über `"cta"` in plan.json änderbar, Standard „Folge für mehr unnötiges Wissen“).

**Bild & Text**
- `head` = 1–3 Wörter GROSS, die das Neue der Szene benennen (nicht „DIE FRAGE“).
- `labels`: kurze Schlagworte (1–4 Wörter) zum Mitlesen ohne Ton. Erlaubte Zone: y 440–1310. `from`/`to` in Szenen-Sekunden.
- Text ohne einzelne Sonderzeichen-Wörter (kein freistehendes „&“, „=“, „%“).

**`caption`** (Beschreibung):
- Erste Zeile = Hook-Frage (wird in der Vorschau angezeigt).
- 1–2 Sätze, die neugierig machen, aber die Antwort **nicht** verraten.
- Kommentar-Aufforderung mit niedriger Hürde: „Wusstest du das? 🤯 oder 🙄“ oder „Welche Frage soll ich als Nächstes klären?“
- „Unnötig gut zu wissen.“ und 4–6 Hashtags (2 breite wie #wissen #fakten, 2–3 thematische, #unnötiggutzuwissen).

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
Regeln (aus Erfahrung):
- Jede Szene braucht eine Kamera (`camera(i, ...)`), sonst bleibt das Bild der vorigen Szene stehen.
- Sichtbarer Bereich bei Abstand 10 und lens 35: ca. 5,8 breit × 10 hoch. Inhalt in der Mitte (z ≈ −1,8 … +2,6) halten, nichts Wichtiges ganz oben/unten (dort liegen Überschrift und Untertitel).
- Leuchtfarben mit Stärke 1–3 (`emis`), sonst werden sie weiß. Für Gegenstände `mat(...)` mit kleiner `estr`.
- Etwas muss sich in jeder Szene bewegen (Kamerafahrt `loc_end`, `grow`, `pop`, `move`, `wobble`, `spin`, `particles_burst`).
- **Szene 1 ist das Vorschaubild:** ab Frame 1 hell, kontrastreich, nah dran und schon in Bewegung (schnelle Kamerafahrt auf das Objekt zu). Kein dunkles, leeres Bild, nichts, das erst einblendet.
- Jede Szene zeigt etwas **Neues** (anderer Ort/Winkel/Objekt) – visueller Wechsel alle 2–4 s hält die Aufmerksamkeit.
- Szenenanfang nicht schwarz: Hauptobjekt spätestens nach 0,2 s sichtbar.
- Draußen-Szenen: `use_sky([ids], elevations=[...])` + `ground()` + `person()`; Sonne steht bei +x. Für Weltall: `earth()`.
- Orte, die zwei Szenen teilen: Objekte der ersten Szene mit `hide_after(obj, RANGES[i][1])` ausblenden.
- Keine Marken, Logos, bekannten Figuren oder realen Personen modellieren.

Vorschau lokal (CPU, ca. 1 Min):
`LIB3D=tools/lib3d.py GPU=0 RX=180 RY=320 SAMPLES=8 MODE=test OUT=/tmp/prev TF="<Mitte und Ende jeder Szene>" python3 arbeit/<slug>/szenen3d.py`
Bilder als Kontaktbogen ansehen, Probleme beheben, bis jede Szene klar lesbar ist.

## 6. Auf dem PC rendern
1. `arbeit/<slug>/` committen und pushen (plan.json, timing.json, szenen3d.py – **keine** Audio-/Schlüsseldateien). SHA merken.
2. Blender-MCP: `exec(... pc_render.py ...); result = start("<slug>", "<sha>", RANGES_LISTE)`
   RANGES_LISTE = `[[start_frame, end_frame], ...]` je Szene (ohne Outro), wie in lib3d: `round(start*30)+1` bis `round((start+dur)*30)`.
3. Alle 3–5 Minuten `result = status()` (lokal mit `sleep` warten). Dauer ca. 1–1,7 s pro Bild.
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
