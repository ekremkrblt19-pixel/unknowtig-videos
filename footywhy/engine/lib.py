"""footywhy helper library: player figures, offer/stat cards, stars, phone, crowd, scoreboard,
goal frame, trophy, confetti, counters. All functions draw onto an RGBA frame `im` (1080x1920)."""
import math, random
import numpy as np
from core import *
from PIL import Image, ImageDraw, ImageFilter
import core as R

GOLD = (222, 184, 92)
BVB = (253, 225, 0)
NAVY = (10, 24, 52)

def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

def stars(d, x, cy, n, k, r=26, alpha=255):
    for i in range(5):
        on = i < n
        s = ease(seg(k, i * 0.12, i * 0.12 + 0.3))
        col = (YELLOW if on else (90, 100, 120)) + (int(alpha * s),)
        star(d, x + i * (r * 2.3), cy, r * (0.6 + 0.4 * s), col)

def player(im, cx, cy, sc, shirt, num_col, number="9", t=0.0, alpha=255):
    """simple stylised footballer, cy = hip height"""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    skin = (226, 180, 140, 255)
    sway = math.sin(t * 3) * 6 * sc
    # legs
    d.line([(cx - 30 * sc, cy), (cx - 45 * sc, cy + 190 * sc)], fill=(30, 30, 40, 255), width=int(44 * sc))
    d.line([(cx + 30 * sc, cy), (cx + 55 * sc, cy + 185 * sc)], fill=(30, 30, 40, 255), width=int(44 * sc))
    for fx in (-50, 62):
        d.ellipse([cx + (fx - 32) * sc, cy + 175 * sc, cx + (fx + 32) * sc, cy + 205 * sc], fill=(20, 20, 20, 255))
    # shorts
    d.rounded_rectangle([cx - 80 * sc, cy - 40 * sc, cx + 80 * sc, cy + 60 * sc], radius=int(20 * sc), fill=(25, 25, 35, 255))
    # torso
    d.rounded_rectangle([cx - 95 * sc + sway, cy - 280 * sc, cx + 95 * sc + sway, cy - 20 * sc], radius=int(40 * sc), fill=shirt + (255,))
    # arms
    d.line([(cx - 85 * sc + sway, cy - 250 * sc), (cx - 140 * sc, cy - 90 * sc)], fill=shirt + (255,), width=int(46 * sc))
    d.line([(cx + 85 * sc + sway, cy - 250 * sc), (cx + 140 * sc, cy - 90 * sc)], fill=shirt + (255,), width=int(46 * sc))
    for hx in (-140, 140):
        d.ellipse([cx + (hx - 22) * sc, cy - 112 * sc, cx + (hx + 22) * sc, cy - 68 * sc], fill=skin)
    # head
    d.ellipse([cx - 62 * sc + sway, cy - 420 * sc, cx + 62 * sc + sway, cy - 290 * sc], fill=skin)
    d.chord([cx - 64 * sc + sway, cy - 428 * sc, cx + 64 * sc + sway, cy - 330 * sc], 180, 360, fill=(40, 28, 20, 255))
    d.text((cx + sway, cy - 160 * sc), number, font=font(int(120 * sc)), fill=num_col + (255,), anchor="mm")
    if alpha < 255:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha / 255)))
    im.alpha_composite(L)

def phone(im, cx, cy, t, k):
    ang = math.sin(t * 22) * 3 * math.sin(math.pi * clamp((t % 1.4) / 0.7)) ** 2
    w, h = 340, 640
    L = Image.new("RGBA", (int(w + 80), int(h + 80)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle([40, 40, 40 + w, 40 + h], radius=60, fill=(20, 20, 26, 255), outline=(120, 130, 150, 255), width=6)
    d.rounded_rectangle([58, 58, 22 + w, 22 + h], radius=46, fill=(28, 60, 110, 255))
    d.rounded_rectangle([40 + w / 2 - 50, 70, 40 + w / 2 + 50, 92], radius=11, fill=(10, 10, 14, 255))
    d.text((40 + w / 2, 190), "INCOMING", font=font(36), fill=(200, 215, 240, 255), anchor="mm")
    d.text((40 + w / 2, 240), "CALL", font=font(36), fill=(200, 215, 240, 255), anchor="mm")
    d.text((40 + w / 2, 340), "AGENT", font=font(56), fill=WHITE + (255,), anchor="mm")
    for i, (cxx, col) in enumerate([(40 + w * 0.27, RED), (40 + w * 0.73, GREEN)]):
        d.ellipse([cxx - 45, 40 + h - 150, cxx + 45, 40 + h - 60], fill=col + (255,))
    L = L.rotate(ang, resample=Image.BICUBIC, expand=False)
    if k < 1:
        L = L.resize((max(1, int(L.width * k)), max(1, int(L.height * k))))
    im.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))
    # ring waves
    d2 = BD(im)
    for i in range(3):
        ph = (t * 1.2 + i / 3) % 1
        r = 260 + ph * 180
        d2.arc([cx - r, cy - r, cx + r, cy + r], 200, 250, fill=YELLOW + (int(220 * (1 - ph) * k),), width=10)
        d2.arc([cx - r, cy - r, cx + r, cy + r], -70, -20, fill=YELLOW + (int(220 * (1 - ph) * k),), width=10)

def offer_card(im, cx, cy, k, letter, club, colA, colB, txt_col, rows, t, sc=1.0, alpha=1.0):
    w, h = 820 * sc, 700 * sc
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0 + 14, y0 + 20, x0 + w + 14, y0 + h + 20], radius=int(50 * sc), fill=(0, 0, 0, 120))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(50 * sc), fill=colA + (255,))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 200 * sc], radius=int(50 * sc), fill=colB + (255,))
    d.rectangle([x0, y0 + 150 * sc, x0 + w, y0 + 200 * sc], fill=colB + (255,))
    # letter badge
    bx, by, br = x0 + 110 * sc, y0 + 100 * sc, 70 * sc
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=NAVY + (255,), outline=YELLOW + (255,), width=int(8 * sc))
    d.text((bx, by + 4 * sc), letter, font=font(int(90 * sc)), fill=YELLOW + (255,), anchor="mm")
    lines = club.split("\n")
    for i, ln in enumerate(lines):
        d.text((x0 + 210 * sc, y0 + (100 + (i - (len(lines) - 1) / 2) * 62) * sc), ln, font=font(int(58 * sc)), fill=txt_col + (255,), anchor="lm")
    for i, (label, n) in enumerate(rows):
        ry = y0 + (290 + i * 130) * sc
        d.text((x0 + 60 * sc, ry), label, font=font(int(54 * sc)), fill=(20, 24, 40, 255) if colA[0] > 200 else WHITE + (255,), anchor="lm")
        stars(d, x0 + 480 * sc, ry, n, clamp((t - 0.4 - i * 0.5) / 0.8), r=int(28 * sc))
    a = alpha * clamp(k * 1.5)
    if a < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    if abs(k - 1) > 1e-3:
        kk = max(0.02, k)
        S = L.resize((int(W * kk), int(H * kk)), Image.BILINEAR)
        L = R.place_scaled(S, cx, cy, kk)
    im.alpha_composite(L)


def seated(im, cx, cy, shirt, num_col, t):
    """player sitting on a bench; cy = seat height"""
    d = BD(im)
    d.rounded_rectangle([cx - 330, cy, cx + 330, cy + 40], radius=12, fill=(130, 140, 160, 255))
    d.rectangle([cx - 300, cy + 40, cx - 280, cy + 190], fill=(90, 100, 120, 255))
    d.rectangle([cx + 280, cy + 40, cx + 300, cy + 190], fill=(90, 100, 120, 255))
    breath = math.sin(t * 2) * 4
    skin = (226, 180, 140, 255)
    # thighs + shins
    d.line([(cx - 30, cy - 20), (cx + 110, cy - 15)], fill=(25, 25, 35, 255), width=56)
    d.line([(cx + 110, cy - 15), (cx + 120, cy + 170)], fill=(30, 30, 40, 255), width=48)
    d.ellipse([cx + 95, cy + 160, cx + 175, cy + 195], fill=(20, 20, 20, 255))
    # torso slumped
    d.rounded_rectangle([cx - 100, cy - 290 + breath, cx + 70, cy - 10], radius=40, fill=shirt + (255,))
    d.line([(cx + 40, cy - 250 + breath), (cx + 120, cy - 60)], fill=shirt + (255,), width=46)
    d.ellipse([cx + 100, cy - 80, cx + 145, cy - 35], fill=skin)
    # head down
    d.ellipse([cx - 45, cy - 420 + breath, cx + 75, cy - 300 + breath], fill=skin)
    d.chord([cx - 47, cy - 428 + breath, cx + 77, cy - 340 + breath], 180, 360, fill=(40, 28, 20, 255))
    d.text((cx - 15, cy - 150 + breath), "9", font=font(110), fill=num_col + (255,), anchor="mm")

def counter(d, cx, cy, label, value, col, a):
    d.rounded_rectangle([cx - 200, cy - 150, cx + 200, cy + 150], radius=40, fill=(10, 20, 40, int(220 * a)), outline=col + (int(255 * a),), width=6)
    text(d, (cx, cy + 25), str(value), 170, col, stroke=8, alpha=255 * a)
    text(d, (cx, cy - 105), label, 46, WHITE, stroke=5, alpha=255 * a)


def money(d, t, a):
    for i in range(9):
        ph = (t * 0.5 + i / 9) % 1
        x = 120 + (i * 113) % 860
        y = 250 + ph * 1100
        ang = math.sin(t * 2 + i)
        if a > 0:
            text(d, (x, y), "£", 70 + (i % 3) * 20, GREEN, stroke=6, alpha=200 * a * (1 - abs(ph - 0.5) * 1.6))


def crowd(im, y0, y1, cols, t, seed, k=1.0, jump=0.3):
    d = BD(im)
    rnd = random.Random(seed)
    for r in range(int((y1 - y0) / 34)):
        y = y0 + r * 34
        for i in range(34):
            x = i * 33 + (r % 2) * 16 + rnd.uniform(-4, 4)
            ph = rnd.uniform(0, 6.28)
            yy = y - abs(math.sin(t * 5 + ph)) * (6 + 14 * jump)
            c = cols[rnd.randrange(len(cols))]
            d.ellipse([x - 12, yy - 12, x + 12, yy + 12], fill=c + (int(230 * k),))

def header(d, t, l1, l2, c2, ep=None):
    a = ease(seg(t, 0.1, 0.5))
    if ep:
        pill(d, W / 2, 285, ep, 46, RED, WHITE, alpha=255 * a)
    text(d, (W / 2, 385), l1, 88, alpha=255 * a)
    text(d, (W / 2, 485), l2, 88, c2, alpha=255 * a)

def fit(d, s, maxw, size):
    while size > 20 and d.textlength(s, font=font(size)) > maxw:
        size -= 2
    return size

def scoreboard(d, cx, cy, l, ls, rs, r, minute, a, lc, rc):
    d.rounded_rectangle([cx - 470, cy - 90, cx + 470, cy + 90], radius=30, fill=(10, 14, 24, int(240 * a)), outline=(80, 90, 110, int(255 * a)), width=5)
    for (x0, x1, lab, col) in [(cx - 450, cx - 190, l, lc), (cx + 190, cx + 450, r, rc)]:
        d.rounded_rectangle([x0, cy - 60, x1, cy + 60], radius=20, fill=col + (int(255 * a),))
        fg = NAVY if sum(col) > 450 else WHITE
        d.text(((x0 + x1) / 2, cy + 3), lab, font=font(fit(d, lab, 230, 60)), fill=fg + (int(255 * a),), anchor="mm")
    d.text((cx, cy + 3), f"{ls} - {rs}", font=font(90), fill=WHITE + (int(255 * a),), anchor="mm")
    pill(d, cx, cy + 135, minute, 50, YELLOW, alpha=255 * a)

def goal_frame(d, cx, cy):
    gw, gh = 760, 420
    x0, y0 = cx - gw / 2, cy - gh / 2
    for i in range(1, 16):
        d.line([(x0 + i * gw / 16, y0), (x0 + i * gw / 16 + 20, y0 + gh)], fill=(220, 230, 240, 70), width=3)
    for j in range(1, 9):
        d.line([(x0, y0 + j * gh / 9), (x0 + gw, y0 + j * gh / 9)], fill=(220, 230, 240, 70), width=3)
    d.line([(x0, y0 + gh + 10), (x0, y0), (x0 + gw, y0), (x0 + gw, y0 + gh + 10)], fill=(250, 250, 250, 255), width=26, joint="curve")
    d.rectangle([x0 - 260, y0 + gh + 10, x0 + gw + 260, y0 + gh + 18], fill=(230, 240, 230, 255))
    return x0, y0, gw, gh

def trophy(im, cx, cy, col, k, t):
    if k < 0.02:
        return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    dark = tuple(int(c * 0.6) for c in col)
    d.arc([cx - 260, cy - 260, cx - 60, cy + 20], 90, 270, fill=dark + (255,), width=34)
    d.arc([cx + 60, cy - 260, cx + 260, cy + 20], 270, 90, fill=dark + (255,), width=34)
    d.chord([cx - 200, cy - 420, cx + 200, cy + 60], 0, 180, fill=col + (255,))
    d.rectangle([cx - 200, cy - 200, cx + 200, cy - 180], fill=col + (255,))
    d.polygon([(cx - 40, cy + 50), (cx + 40, cy + 50), (cx + 25, cy + 190), (cx - 25, cy + 190)], fill=dark + (255,))
    d.rounded_rectangle([cx - 140, cy + 180, cx + 140, cy + 250], radius=12, fill=col + (255,))
    d.rounded_rectangle([cx - 170, cy + 245, cx + 170, cy + 320], radius=12, fill=(40, 30, 25, 255))
    # shading: highlight stripe + dark side
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.ellipse([cx - 150, cy - 190, cx - 80, cy - 20], fill=(255, 255, 255, 120))
    hd.ellipse([cx + 90, cy - 190, cx + 210, cy + 50], fill=(0, 0, 0, 70))
    hl = hl.filter(ImageFilter.GaussianBlur(18))
    mask = L.getchannel("A")
    hl.putalpha(Image.fromarray((__import__("numpy").minimum(__import__("numpy").asarray(hl.getchannel("A")), __import__("numpy").asarray(mask))).astype("uint8")))
    L.alpha_composite(hl)
    glow = L.filter(ImageFilter.GaussianBlur(40))
    glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.5)))
    S = Image.new("RGBA", (W, H), (0, 0, 0, 0)); S.alpha_composite(glow); S.alpha_composite(L)
    if abs(k - 1) > 1e-3:
        S = R.place_scaled(S.resize((int(W * k), int(H * k)), Image.BILINEAR), cx, cy, k)
    im.alpha_composite(S)

def confetti(im, t, a):
    d = BD(im)
    rnd = random.Random(5)
    cols = [YELLOW, WHITE, RED, GREEN, (90, 160, 255)]
    for i in range(60):
        x0 = rnd.uniform(0, W); sp = rnd.uniform(150, 320); ph = rnd.uniform(0, 1)
        y = ((t * sp + ph * 1500) % 1400) + 200
        x = x0 + math.sin(t * 2 + i) * 30
        ang = t * 4 + i
        w, h = 14 * abs(math.cos(ang)) + 3, 22
        d.rectangle([x - w, y - h / 2, x + w, y + h / 2], fill=cols[i % 5] + (int(230 * a),))

