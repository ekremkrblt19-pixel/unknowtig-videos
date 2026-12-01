"""footywhy core: background, 3D sphere shader (Telstar/old ball/earth), TV, pitch, text, subtitles, scene renderer."""
import json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool

W, H, FPS = 1080, 1920, 30
BASE = os.getcwd()  # set by build.py to the video folder
FONT = next((f for f in ["/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if os.path.exists(f)), None)
YELLOW = (255, 210, 63)
GREEN = (60, 230, 130)
RED = (255, 70, 70)
WHITE = (255, 255, 255)

_fonts = {}
def font(s):
    if s not in _fonts:
        _fonts[s] = ImageFont.truetype(FONT, s)
    return _fonts[s]

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def back(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def seg(t, a, b):
    return clamp((t - a) / max(1e-6, b - a))

# ---------------- background ----------------
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    top = np.array([16, 40, 80], float)
    bot = np.array([5, 12, 28], float)
    g = top * (1 - y[..., None]) + bot * y[..., None]
    g = np.broadcast_to(g, (H, W, 3)).copy()
    yy = np.linspace(-1, 1, H)[:, None]
    glow = np.exp(-((x * 1.1) ** 2 + ((yy + 0.15) * 1.6) ** 2) * 2.2)
    g += glow[..., None] * np.array([30, 70, 90])
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))

BG = None
rng = np.random.default_rng(3)
PARTS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(3, 9), rng.uniform(10, 40), rng.uniform(0, 6.28)) for _ in range(28)]

def base_frame(T):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    for (x, y, r, sp, ph) in PARTS:
        yy = (y - T * sp) % H
        a = int(40 + 30 * math.sin(T * 1.5 + ph))
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(140, 200, 255, a))
    return im

# ---------------- 3D sphere shader ----------------
PHI = (1 + 5 ** 0.5) / 2
ICO = []
for a in (-1, 1):
    for b in (-PHI, PHI):
        ICO += [(0, a, b), (a, b, 0), (b, 0, a)]
ICO = np.array(ICO, float)
ICO /= np.linalg.norm(ICO, axis=1, keepdims=True)
faces = []
for i in range(12):
    for j in range(i + 1, 12):
        for k in range(j + 1, 12):
            if min(ICO[i] @ ICO[j], ICO[j] @ ICO[k], ICO[i] @ ICO[k]) > 0.4:
                faces.append(ICO[i] + ICO[j] + ICO[k])
FACES = np.array(faces)
FACES /= np.linalg.norm(FACES, axis=1, keepdims=True)
TEL_CENTERS = np.vstack([ICO, FACES])  # 12 pentagons, 20 hexagons
TEL_BIAS = np.array([0.0] * 12 + [0.045] * 20)

OLD_CENTERS = []
for ax in range(3):
    for s in (-1, 1):
        v = [0, 0, 0]; v[ax] = s; OLD_CENTERS.append(v)
for s1 in (-1, 1):
    for s2 in (-1, 1):
        for s3 in (-1, 1):
            OLD_CENTERS.append([s1, s2, s3])
OLD_CENTERS = np.array(OLD_CENTERS, float)
OLD_CENTERS /= np.linalg.norm(OLD_CENTERS, axis=1, keepdims=True)

erng = np.random.default_rng(7)
EARTH_BLOBS = erng.normal(size=(26, 3)); EARTH_BLOBS /= np.linalg.norm(EARTH_BLOBS, axis=1, keepdims=True)
EARTH_SIZE = erng.uniform(0.03, 0.1, 26)

def rotm(ax, ay, az=0.0):
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

_grid = {}
def sphere(R, rot, kind="telstar", gray=False):
    R = int(R)
    if R < 4:
        R = 4
    key = R
    if key not in _grid:
        n = 2 * R + 4
        c = (np.arange(n) - n / 2 + 0.5) / R
        X, Y = np.meshgrid(c, c)
        r = np.sqrt(X ** 2 + Y ** 2)
        _grid[key] = (X, Y, r, n)
    X, Y, r, n = _grid[key]
    inside = r < 1.0 + 1.5 / R
    Z = np.sqrt(np.clip(1 - r ** 2, 0, 1))
    N = np.stack([X, -Y, Z], -1)
    loc = N @ rot  # view -> object coords
    if kind == "telstar":
        sc = loc @ TEL_CENTERS.T + TEL_BIAS
        part = np.partition(sc, -2, axis=-1)
        top1, top2 = part[..., -1], part[..., -2]
        idx = np.argmax(sc, -1)
        base = np.where((idx < 12)[..., None], np.array([22, 22, 26.0]), np.array([238, 238, 232.0]))
        seam = 1 - np.clip((top1 - top2) / 0.018, 0, 1)
        base = base * (1 - 0.55 * seam[..., None]) + np.array([60, 60, 60.0]) * 0.0
    elif kind == "old":
        sc = loc @ OLD_CENTERS.T
        part = np.partition(sc, -2, axis=-1)
        seam = 1 - np.clip((part[..., -1] - part[..., -2]) / 0.03, 0, 1)
        tone = 0.92 + 0.08 * np.sin(loc[..., 0] * 9) * np.sin(loc[..., 1] * 7)
        base = np.array([150, 88, 45.0]) * tone[..., None]
        base = base * (1 - 0.6 * seam[..., None])
    else:  # earth
        sc = loc @ EARTH_BLOBS.T
        land = np.max((sc - (1 - EARTH_SIZE)) / EARTH_SIZE, -1)
        landm = np.clip(land * 6, 0, 1)
        base = np.array([30, 90, 190.0]) * (1 - landm[..., None]) + np.array([60, 160, 80.0]) * landm[..., None]
        polar = np.clip((np.abs(loc[..., 1]) - 0.85) * 8, 0, 1)
        base = base * (1 - polar[..., None]) + 235 * polar[..., None]
    L = np.array([-0.45, 0.55, 0.7]); L /= np.linalg.norm(L)
    Hh = L + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    diff = np.clip(N @ L, 0, 1)
    spec = np.clip(N @ Hh, 0, 1) ** 35
    rim = Z ** 0.35
    col = base * (0.28 + 0.85 * diff[..., None]) * (0.55 + 0.45 * rim[..., None]) + 200 * spec[..., None] * 0.55
    if kind == "earth":
        atm = np.clip(1 - Z, 0, 1) ** 2
        col = col + atm[..., None] * np.array([60, 120, 255.0]) * 0.8
    if gray:
        g = col @ np.array([0.299, 0.587, 0.114])
        col = np.repeat(g[..., None], 3, -1)
    alpha = np.clip((1 - r) * R + 0.5, 0, 1)
    rgba = np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")

def paste_ball(im, cx, cy, R, rot, kind="telstar", gray=False, shadow=True):
    if R < 2:
        return
    if shadow:
        sh = Image.new("RGBA", (int(R * 2.6), int(R * 0.7)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([R * 0.3, R * 0.15, R * 2.3, R * 0.55], fill=(0, 0, 0, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(R * 0.08 + 1))
        im.alpha_composite(sh, (int(cx - R * 1.3), int(cy + R * 0.85)))
    b = sphere(R, rot, kind, gray)
    im.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))


class BD:
    """Draw that blends semi-transparent shapes correctly on RGBA images."""
    def __init__(self, im):
        self.im = im
        self._d = ImageDraw.Draw(im)
    def textlength(self, *a, **k):
        return self._d.textlength(*a, **k)
    def __getattr__(self, name):
        def f(*a, **k):
            ov = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
            getattr(ImageDraw.Draw(ov), name)(*a, **k)
            self.im.alpha_composite(ov)
        return f

# ---------------- text helpers ----------------
def text(d, xy, s, size, fill=WHITE, stroke=8, anchor="mm", alpha=255):
    if alpha <= 0:
        return
    f = font(size)
    fill = fill[:3] + (int(alpha),)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, int(alpha * 0.85)))

def pill(d, cx, cy, s, size, bg, fg=(0, 0, 0), alpha=255, pad=28):
    f = font(size)
    w = d.textlength(s, font=f)
    h = size * 1.35
    d.rounded_rectangle([cx - w / 2 - pad, cy - h / 2, cx + w / 2 + pad, cy + h / 2], radius=h / 2, fill=bg[:3] + (int(alpha),))
    d.text((cx, cy + size * 0.04), s, font=f, fill=fg[:3] + (int(alpha),), anchor="mm")

def title(im, T, s, y=360, size=96, color=WHITE, start=0.1):
    d = BD(im)
    k = ease(seg(T, start, start + 0.4))
    text(d, (W / 2, y + (1 - k) * 60), s, size, color, alpha=255 * k)

# ---------------- pitch / TV ----------------
def pitch(w, h, gray, ball_pos, ball_rot, kind):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    stripes = 8
    for i in range(stripes):
        c = (52, 140, 60) if i % 2 == 0 else (46, 126, 54)
        d.rectangle([i * w / stripes, 0, (i + 1) * w / stripes, h], fill=c)
    lw = 4
    d.rectangle([20, 20, w - 20, h - 20], outline=(235, 235, 235), width=lw)
    d.line([w / 2, 20, w / 2, h - 20], fill=(235, 235, 235), width=lw)
    d.ellipse([w / 2 - 70, h / 2 - 70, w / 2 + 70, h / 2 + 70], outline=(235, 235, 235), width=lw)
    bx, by = ball_pos
    R = h * 0.075
    paste_ball(im, bx * w, by * h, R, ball_rot, kind, False, shadow=True)
    if gray:
        im = im.convert("L").convert("RGBA")
        # slight contrast loss + noise for old TV look
        a = np.asarray(im).astype(float)
        m = a[..., :3].mean()
        a[..., :3] = (a[..., :3] - m) * (0.55 if kind == 'old' else 0.9) + m + 15
        a[..., :3] += np.random.default_rng(int(bx * 1000)).normal(0, 6, a[..., :3].shape)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return im

def tv(im, cx, cy, scale, screen_img, alpha=1.0):
    bw, bh = 820 * scale, 620 * scale
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2
    dep = 40 * scale
    # antennas
    d.line([cx, y0 - dep, cx - 170 * scale, y0 - 150 * scale], fill=(200, 200, 210), width=max(2, int(8 * scale)))
    d.line([cx, y0 - dep, cx + 150 * scale, y0 - 170 * scale], fill=(200, 200, 210), width=max(2, int(8 * scale)))
    d.ellipse([cx - 50 * scale, y0 - dep - 35 * scale, cx + 50 * scale, y0 - dep + 20 * scale], fill=(70, 50, 40))
    # 3D top and side faces
    d.polygon([(x0, y0), (x0 + dep, y0 - dep), (x1 + dep, y0 - dep), (x1, y0)], fill=(150, 98, 60))
    d.polygon([(x1, y0), (x1 + dep, y0 - dep), (x1 + dep, y1 - dep), (x1, y1)], fill=(88, 56, 34))
    d.rounded_rectangle([x0, y0, x1, y1], radius=40 * scale, fill=(122, 80, 48))
    # legs
    d.line([x0 + 90 * scale, y1, x0 + 60 * scale, y1 + 70 * scale], fill=(60, 40, 28), width=max(2, int(14 * scale)))
    d.line([x1 - 90 * scale, y1, x1 - 60 * scale, y1 + 70 * scale], fill=(60, 40, 28), width=max(2, int(14 * scale)))
    # screen
    sx0, sy0 = x0 + 50 * scale, y0 + 50 * scale
    sw, sh = 560 * scale, bh - 100 * scale
    d.rounded_rectangle([sx0 - 12 * scale, sy0 - 12 * scale, sx0 + sw + 12 * scale, sy0 + sh + 12 * scale], radius=46 * scale, fill=(30, 26, 24))
    # knobs panel
    kx = sx0 + sw + (x1 - sx0 - sw) / 2
    for i, ky in enumerate([sy0 + 70 * scale, sy0 + 200 * scale]):
        r = 42 * scale
        d.ellipse([kx - r, ky - r, kx + r, ky + r], fill=(210, 190, 160), outline=(60, 40, 28), width=max(1, int(5 * scale)))
        d.line([kx, ky, kx + r * 0.8 * math.cos(i * 2 + 0.6), ky - r * 0.8 * math.sin(i * 2 + 0.6)], fill=(60, 40, 28), width=max(1, int(6 * scale)))
    for j in range(5):
        gy = sy0 + 300 * scale + j * 30 * scale
        d.line([kx - 50 * scale, gy, kx + 50 * scale, gy], fill=(80, 52, 32), width=max(1, int(8 * scale)))
    if screen_img is not None:
        s = screen_img.resize((int(sw), int(sh)), Image.LANCZOS)
        m = Image.new("L", s.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, s.width - 1, s.height - 1], radius=40 * scale, fill=255)
        # vignette + scanlines
        a = np.asarray(s).astype(float)
        yy = np.linspace(-1, 1, s.height)[:, None]; xx = np.linspace(-1, 1, s.width)[None, :]
        vig = 1 - 0.35 * (xx ** 2 + yy ** 2)
        a[..., :3] *= vig[..., None]
        a[::4, :, :3] *= 0.86
        s = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        layer.paste(s, (int(sx0), int(sy0)), m)
        # glass reflection
        gl = Image.new("RGBA", s.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).polygon([(0, 0), (s.width * 0.45, 0), (s.width * 0.15, s.height), (0, s.height)], fill=(255, 255, 255, 22))
        layer.alpha_composite(gl, (int(sx0), int(sy0)))
    if alpha < 1:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer.putalpha(a)
    im.alpha_composite(layer)
    return (sx0, sy0, sw, sh)

def scaled_layer(fn, cx, cy, s):
    """render fn into a layer, then scale around (cx, cy)"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fn(layer)
    if abs(s - 1) < 1e-3:
        return layer
    s = max(0.01, s)
    nw, nh = int(W * s), int(H * s)
    sc = layer.resize((nw, nh), Image.BILINEAR)
    return place_scaled(sc, cx, cy, s)

def place_scaled(sc, cx, cy, s):
    ox, oy = cx - cx * s, cy - cy * s
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    left, top = int(round(max(0, -ox))), int(round(max(0, -oy)))
    crop = sc.crop((left, top, left + W - max(0, int(round(ox))), top + H - max(0, int(round(oy)))))
    out.alpha_composite(crop, (max(0, int(round(ox))), max(0, int(round(oy)))))
    return out

SCENES = []
KEYWORDS = {}

# ---------------- subtitles ----------------
def chunks(words):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        punct = re.search(r"[.,?!:]$", w["w"])
        if len(cur) >= 4 or punct:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out

def subtitles(im, t, words):
    if not words:
        return
    cur = None
    for i, w in enumerate(words):
        if w["s"] <= t + 0.02:
            cur = i
    if cur is None:
        cur = 0
    ch = next(c for c in chunks(words) if cur in c)
    d = BD(im)
    f = font(74)
    parts = [words[i]["w"] for i in ch]
    space = d.textlength(" ", font=f)
    widths = [d.textlength(p, font=f) for p in parts]
    total = sum(widths) + space * (len(parts) - 1)
    lines = [list(range(len(parts)))]
    if total > 960:
        mid = (len(parts) + 1) // 2
        lines = [list(range(mid)), list(range(mid, len(parts)))]
    y0 = 1440 - (len(lines) - 1) * 50
    for li, line in enumerate(lines):
        lw = sum(widths[j] for j in line) + space * (len(line) - 1)
        x = W / 2 - lw / 2
        y = y0 + li * 100
        for j in line:
            wi = ch[j]
            active = wi == cur
            col = YELLOW if active else WHITE
            sc = 1.0
            d.text((x, y), parts[j], font=f, fill=col, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
            x += widths[j] + space

# ---------------- render ----------------
def render_scene(args):
    idx, sc, T0 = args
    global BG
    BG = make_bg()
    D = sc["dur"]
    nfr = int(round(D * FPS))
    ctx = {}
    for kw, name in KEYWORDS.get(sc["id"], {}).items():
        for w in sc["words"]:
            if re.sub(r"[^a-z]", "", w["w"].lower()) == kw:
                ctx[name] = w["s"]; break
    out = os.path.join(BASE, "parts", f"s{idx:02d}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(nfr):
        t = fi / FPS
        im = base_frame(T0 + t).convert("RGBA")
        SCENES[idx](im, t, D, ctx)
        # quick fade between scenes
        subtitles(im, t, sc["words"])
        frame = im.convert("RGB")
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()
    return out

