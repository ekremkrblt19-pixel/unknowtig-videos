"""Build one footywhy video.
Usage (run from anywhere):
  python3 build.py <video_dir> tts        # ElevenLabs voice + word timings (needs env XI_KEY)
  python3 build.py <video_dir> preview    # contact sheet <video_dir>/sheet.png (frames at 30% and 85% of each scene)
  python3 build.py <video_dir> render     # renders + assembles <video_dir>/video.mp4 with @footywhy watermark
<video_dir> must contain scenes.json ([{"id","text"}...]) and scenes.py (defines SCENES list and KEYWORDS dict).
"""
import sys, os, json, re, base64, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as R
from PIL import Image

VOICE = os.environ.get("XI_VOICE", "nPczCjzI2devNBz1zQrb")  # Brian

def tts(vd):
    import requests
    key = os.environ["XI_KEY"]
    sc = json.load(open(os.path.join(vd, "scenes.json")))
    os.makedirs(os.path.join(vd, "audio"), exist_ok=True)
    out = []
    for i, s in enumerate(sc):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps", headers={"xi-api-key": key},
            json={"text": s["text"], "model_id": "eleven_multilingual_v2",
                  "voice_settings": {"stability": float(os.environ.get("XI_STABILITY", 0.45)), "similarity_boost": 0.8, "style": float(os.environ.get("XI_STYLE", 0.35)), "use_speaker_boost": True},
                  "previous_text": sc[i - 1]["text"] if i else None, "next_text": sc[i + 1]["text"] if i + 1 < len(sc) else None}, timeout=120)
        r.raise_for_status(); j = r.json()
        ap = os.path.join(vd, "audio", f"{i:02d}.mp3")
        open(ap, "wb").write(base64.b64decode(j["audio_base64"]))
        al = j["alignment"]; words, cur = [], None
        for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
            if c.isspace():
                if cur: words.append(cur); cur = None
            elif cur is None: cur = {"w": c, "s": a, "e": b}
            else: cur["w"] += c; cur["e"] = b
        if cur: words.append(cur)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ap]))
        out.append({"id": s["id"], "dur": dur + 0.35, "words": words}); print("tts", i, round(dur, 2), flush=True)
    json.dump(out, open(os.path.join(vd, "timing.json"), "w"), indent=1)

def load(vd):
    R.BASE = vd
    spec = importlib.util.spec_from_file_location("scenes_mod", os.path.join(vd, "scenes.py"))
    m = importlib.util.module_from_spec(spec); sys.path.insert(0, vd); spec.loader.exec_module(m)
    R.SCENES, R.KEYWORDS = m.SCENES, m.KEYWORDS
    return json.load(open(os.path.join(vd, "timing.json")))

def ctx_for(sc):
    ctx = {}
    for kw, name in R.KEYWORDS.get(sc["id"], {}).items():
        for w in sc["words"]:
            if re.sub(r"[^a-z0-9]", "", w["w"].lower()) == kw:
                ctx[name] = w["s"]; break
    return ctx

def preview(vd):
    timing = load(vd); R.BG = R.make_bg(); ims = []
    for idx, sc in enumerate(timing):
        for f in (0.3, 0.85):
            t = sc["dur"] * f
            im = R.base_frame(t).convert("RGBA"); R.SCENES[idx](im, t, sc["dur"], ctx_for(sc)); R.subtitles(im, t, sc["words"])
            ims.append(im.convert("RGB").resize((270, 480)))
    cols = 8
    sheet = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)))
    for i, m in enumerate(ims): sheet.paste(m, (270 * (i % cols), 480 * (i // cols)))
    sheet.save(os.path.join(vd, "sheet.png")); print("sheet", os.path.join(vd, "sheet.png"))

def render(vd):
    from multiprocessing import Pool
    timing = load(vd)
    os.makedirs(os.path.join(vd, "parts"), exist_ok=True)
    T0s, acc = [], 0
    for sc in timing: T0s.append(acc); acc += sc["dur"]
    with Pool(2) as pool:
        for r in pool.imap_unordered(R.render_scene, [(i, timing[i], T0s[i]) for i in range(len(timing))]): print("done", r, flush=True)
    open(os.path.join(vd, "vlist.txt"), "w").write("".join(f"file 'parts/s{i:02d}.mp4'\n" for i in range(len(timing))))
    inputs, flt = [], ""
    for i, s in enumerate(timing):
        inputs += ["-i", os.path.join(vd, "audio", f"{i:02d}.mp3")]; flt += f"[{i}:a]aresample=44100,apad=whole_dur={s['dur']:.4f}[a{i}];"
    flt += "".join(f"[a{i}]" for i in range(len(timing))) + f"concat=n={len(timing)}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", flt, "-map", "[out]", os.path.join(vd, "voice.wav")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(vd, "vlist.txt"), "-i", os.path.join(vd, "voice.wav"),
                    "-i", os.path.join(HERE, "..", "assets", "watermark.png"), "-filter_complex", "[0:v][2:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    os.path.join(vd, "video.mp4")], check=True)
    print("video", os.path.join(vd, "video.mp4"))

if __name__ == "__main__":
    vd = os.path.abspath(sys.argv[1])
    {"tts": tts, "preview": preview, "render": render}[sys.argv[2]](vd)
