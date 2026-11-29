"""Stimme + Wort-Zeitstempel über ElevenLabs.
Aufruf: ELEVEN_KEY=... python3 tools/tts.py arbeit/plan.json arbeit/
Erzeugt arbeit/stimme.wav und arbeit/timing.json (Szenen + Outro mit Wortzeiten)."""
import json, base64, subprocess, sys, os, urllib.request, wave
import numpy as np

plan = json.load(open(sys.argv[1])); outdir = sys.argv[2]
KEY = os.environ["ELEVEN_KEY"].strip()
VOICE = plan.get("voice", "JBFqnCBsd6RMkjVDRZzb")
PAUSE, SR, OUTRO = float(plan.get("pause", 0.12)), 44100, 2.6
SPEED = float(plan.get("speed", 1.1))

def tts(text, out_mp3):
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.45, "similarity_boost": 0.75, "style": 0.3, "speed": SPEED}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=120))
    open(out_mp3, "wb").write(base64.b64decode(d["audio_base64"]))
    return d["alignment"]

def decode(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)

out, timing, t0 = [], [], 0.0
for s in plan["scenes"]:
    text = s["text"].replace(" –", ",").replace(" -", ",")
    al = tts(text, os.path.join(outdir, f"s{s['id']}.mp3"))
    spans, cur = [], None
    for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur: spans.append(cur); cur = None
        else:
            cur = [a, b] if cur is None else [cur[0], b]
    if cur: spans.append(cur)
    words = [w for w in s["text"].split() if w not in ("–", "-")]
    if len(words) != len(spans):
        raise SystemExit(f"Szene {s['id']}: {len(words)} Wörter, aber {len(spans)} Zeitspannen – Text ohne Sonderzeichen-Wörter schreiben")
    a = decode(os.path.join(outdir, f"s{s['id']}.mp3"))
    dur = len(a) / SR + PAUSE
    timing.append({"id": s["id"], "start": t0, "dur": dur,
                   "words": [{"w": w, "start": t0 + sp[0], "end": t0 + sp[1]} for w, sp in zip(words, spans)]})
    out += [a, np.zeros(int(PAUSE * SR), np.float32)]; t0 += dur
timing.append({"id": len(plan["scenes"]) + 1, "start": t0, "dur": OUTRO, "words": [], "outro": True})
out.append(np.zeros(int(OUTRO * SR), np.float32))
full = np.concatenate(out)
with wave.open(os.path.join(outdir, "stimme.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.clip(full, -32767, 32767).astype(np.int16).tobytes())
json.dump(timing, open(os.path.join(outdir, "timing.json"), "w"), ensure_ascii=False, indent=1)
print("Gesamt", round(t0 + OUTRO, 2), "s; DURS =", [round(t["dur"], 3) for t in timing[:-1]])
