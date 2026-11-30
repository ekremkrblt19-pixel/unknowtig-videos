"""Legt Überschriften, Beschriftungen, Wort-für-Wort-Untertitel, das 3D-Outro und die Stimme über das 3D-Rendering.
Aufruf:
  python3 tools/compose.py arbeit/plan.json arbeit/timing.json arbeit/render.mp4 arbeit/stimme.wav ausgabe.mp4
  python3 tools/compose.py ... --stills 5.0 12.5      (nur Prüfbilder arbeit/cs_XXXX.png)
render.mp4 = alle Szenen ohne Outro (720x1280 oder größer, 30 fps). Das Outro kommt aus assets/outro_erde.mp4."""
import json, math, subprocess, sys, os
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
if not os.path.exists(FONT):
    FONT = os.path.join(HERE, "..", "assets", "Poppins-Bold.ttf")
COLORS = {"white": (255, 255, 255), "yellow": (255, 213, 79), "blue": (79, 195, 247), "red": (255, 90, 95),
          "violet": (179, 136, 255), "grey": (170, 180, 205), "orange": (255, 167, 38), "green": (102, 220, 120)}
YEL, WHITE, BLUE, DARK = COLORS["yellow"], COLORS["white"], COLORS["blue"], (10, 18, 40)
OUTRO_CLIP = os.path.join(HERE, "..", "assets", "outro_erde.mp4")

args = [a for a in sys.argv[1:] if not a.startswith("--")]
STILLS = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1:]] if "--stills" in sys.argv else None
plan = json.load(open(args[0])); timing = json.load(open(args[1])); SRC, AUDIO = args[2], args[3]
OUT = args[4] if len(args) > 4 else "ausgabe.mp4"
SCN = {s["id"]: s for s in plan["scenes"]}
TOTAL = timing[-1]["start"] + timing[-1]["dur"]

_fc = {}
def F(s):
    s = max(8, int(s))
    if s not in _fc: _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def A(c, a): return (c[0], c[1], c[2], int(clamp(a) * 255))

def label(d, x, y, s, size, col, a, anchor="mm", stroke=5):
    if a <= 0: return
    d.text((x, y), s, font=F(size), fill=A(col, a), anchor=anchor, stroke_width=stroke, stroke_fill=A(DARK, a * 0.9))

def groups(words):
    clauses, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if w["w"][-1] in ",.?!:": clauses.append(cur); cur = []
    if cur: clauses.append(cur)
    out = []
    for c in clauses:
        n = math.ceil(len(c) / 4); k = math.ceil(len(c) / n)
        out += [c[j:j + k] for j in range(0, len(c), k)]
    return out

def draw_subs(frame, words, t):
    if not words: return
    gs = groups(words); cur = 0
    for i, w in enumerate(words):
        if t >= w["start"] - 0.02: cur = i
    g = next(g for g in gs if cur in g)
    size = 76
    while True:
        f = F(size); sp = f.getlength(" ")
        widths = [f.getlength(words[i]["w"]) for i in g]
        tw = sum(widths) + sp * (len(g) - 1)
        if tw <= 940 or size <= 50: break
        size -= 4
    cy = 1425
    box = Image.new("RGBA", (int(tw + 70), 140), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((0, 0, box.width - 1, 139), 36, fill=(5, 10, 25, 175))
    frame.alpha_composite(box, (int(W / 2 - box.width / 2), cy - 70))
    d = ImageDraw.Draw(frame); x = W / 2 - tw / 2
    for i, wd in zip(g, widths):
        col = YEL if (i == cur and words[i]["start"] - 0.02 <= t) else WHITE
        d.text((x, cy), words[i]["w"], font=f, fill=col, anchor="lm", stroke_width=4, stroke_fill=DARK)
        x += wd + sp

def _segments(line):
    """'3 Jahre [Physik] in [30 Sekunden]' -> [(text, gelb?), ...]"""
    out, cur, hi = [], "", False
    for ch in line:
        if ch == "[":
            if cur: out.append((cur, hi)); cur = ""
            hi = True
        elif ch == "]":
            if cur: out.append((cur, hi)); cur = ""
            hi = False
        else:
            cur += ch
    if cur: out.append((cur, hi))
    return out

def draw_hook(img, d, hook, lt, dur):
    """Hook ab dem ersten Bild: große leuchtende Schrift, Schlüsselwörter in [Klammern] gelb, kurzer Zoom-Punch."""
    lines = hook["lines"]
    punch = 1.0 + 0.12 * (1 - ease(lt / 0.25))
    out = 1 - ease((lt - (dur - 0.35)) / 0.3)
    size0 = hook.get("size", 100)
    y = hook.get("y", 740)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    sharp = []
    size = size0 * punch
    for ln in lines:
        plain = "".join(t for t, _ in _segments(ln))
        while F(size).getlength(plain) > 960 and size > 50: size -= 4
    for ln in lines:
        segs = _segments(ln); plain = "".join(t for t, _ in segs)
        f = F(size); x = W / 2 - f.getlength(plain) / 2
        for t, hi in segs:
            col = YEL if hi else WHITE
            ld.text((x, y), t, font=f, fill=A(col, out), anchor="lm")
            sharp.append((x, y, t, f, col))
            x += f.getlength(t)
        y += size * 1.2
    # Leuchten: weichgezeichnete Kopie unter die scharfe Schrift
    glow = layer.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(70 * out))))
    img.alpha_composite(glow); img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    for x, yy, t, f, col in sharp:
        d.text((x, yy), t, font=f, fill=A(col, out), anchor="lm", stroke_width=3, stroke_fill=A(DARK, out * 0.6))
    return d

def compose(args):
    i, raw = args
    t = i / FPS
    sc = next((s for s in timing if s["start"] <= t < s["start"] + s["dur"]), timing[-1])
    lt = t - sc["start"]
    img = Image.frombytes("RGB", (W, H), raw).convert("RGBA")
    if sc.get("outro"):
        o = ease(lt / 0.6)
        img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(14)), o)
        img.alpha_composite(Image.new("RGBA", (W, H), (5, 10, 25, int(150 * o))))
        d = ImageDraw.Draw(img)
        s1 = ease((lt - 0.2) / 0.5); s2 = ease((lt - 0.55) / 0.5); s3 = ease((lt - 0.9) / 0.5)
        d.text((W / 2, 820 + 30 * (1 - s1)), "Unnötig", font=F(130), fill=A(WHITE, s1), anchor="mm")
        d.text((W / 2, 960 + 30 * (1 - s2)), "gut zu wissen.", font=F(110), fill=A(YEL, s2), anchor="mm")
        d.rounded_rectangle((W / 2 - 140 * s3, 1060, W / 2 + 140 * s3, 1070), 5, fill=A(BLUE, s3))
        # Call to Action
        s4 = ease((lt - 1.1) / 0.4)
        if s4 > 0:
            cta = plan.get("cta", "Folge für mehr unnötiges Wissen")
            pulse = 1 + 0.04 * math.sin(max(0, lt - 1.5) * 7)
            f = F(48 * pulse); tw = f.getlength(cta)
            bx = Image.new("RGBA", (int(tw + 80), 110), (0, 0, 0, 0))
            ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, 109), 55, fill=A(YEL, s4))
            img.alpha_composite(bx, (int(W / 2 - bx.width / 2), int(1190 + 20 * (1 - s4))))
            d = ImageDraw.Draw(img)
            d.text((W / 2, 1245 + 20 * (1 - s4)), cta, font=f, fill=A(DARK, s4), anchor="mm")
        return img.convert("RGB").tobytes()
    s = SCN[sc["id"]]; d = ImageDraw.Draw(img)
    hook = plan.get("hook")
    if hook and sc["id"] == 1:
        draw_hook(img, d, hook, lt, sc["dur"])
    hv = 1.0 if (hook and sc["id"] == 1) else ease(lt / 0.2)
    head = "" if (hook and sc["id"] == 1) else s.get("head", "")
    label(d, W / 2, 335 + 12 * (1 - hv), head, 58, YEL, hv, stroke=4)
    if head:
        d.rounded_rectangle((W / 2 - 60 * hv, 382, W / 2 + 60 * hv, 389), 3, fill=A(YEL, hv))
    for lb in s.get("labels", []):
        a = ease((lt - lb.get("from", 0.3)) / 0.4)
        if lb.get("to") is not None:
            a *= 1 - ease((lt - lb["to"]) / 0.4)
        label(d, lb["x"], lb["y"], lb["text"], lb.get("size", 52), COLORS.get(lb.get("color", "white"), WHITE), a,
              anchor=lb.get("anchor", "mm"), stroke=lb.get("stroke", 5))
    if not (hook and sc["id"] == 1):
        draw_subs(img, sc["words"], t)
    return img.convert("RGB").tobytes()

def frames():
    """Szenen-Render + Outro-Clip hintereinander, auf 1080x1920 skaliert"""
    i = 0
    n_scenes = int(round(timing[-1]["start"] * FPS))
    n_total = int(round(TOTAL * FPS))
    for src, limit in ((SRC, n_scenes), (OUTRO_CLIP, n_total)):
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}",
                               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        last = None
        while i < limit:
            raw = pr.stdout.read(W * H * 3)
            if len(raw) < W * H * 3:
                if last is None: break
                raw = last            # Clip zu kurz: letztes Bild halten
            last = raw
            yield i, raw; i += 1
        pr.kill()

if __name__ == "__main__":
    if STILLS:
        want = set(int(x * FPS) for x in STILLS); od = os.path.dirname(os.path.abspath(args[0]))
        for i, raw in frames():
            if i in want:
                Image.frombytes("RGB", (W, H), compose((i, raw))).save(os.path.join(od, f"cs_{i:04d}.png"))
            if i > max(want): break
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", AUDIO, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
                          stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for b in pool.imap(compose, frames(), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print("fertig:", OUT)
