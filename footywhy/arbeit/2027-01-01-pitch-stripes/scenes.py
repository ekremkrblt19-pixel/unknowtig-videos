"""Why are football pitches mowed in stripes?"""
import math
from core import *
from lib import *

NAVY = (10, 20, 40)
LIGHT = (120, 196, 92)
DARK = (52, 118, 44)
MID = (84, 156, 66)
SKY = (120, 170, 230)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def heads(d, l1, l2, t, c2=YELLOW, s1=100, s2=104):
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330 - (1 - a) * 50), l1, s1, alpha=255 * a)
    if l2:
        text(d, (W / 2, 445 - (1 - a) * 50), l2, s2, c2, alpha=255 * a)
    return a


def mix(c1, c2, k):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))


def pitch_top(d, x0, y0, x1, y1, n, prog, a, swap=0.0, lines=True):
    """top-down pitch, goals left/right, n stripes across the pitch (vertical bands).
    prog: 0..1 share of stripes mowed (left to right). swap: 0..1 light/dark exchange."""
    A = int(255 * a)
    d.rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], radius=24, fill=(30, 70, 30, A))
    w = (x1 - x0) / n
    done = prog * n
    for i in range(n):
        even = (i % 2 == 0)
        lit = mix(LIGHT, DARK, swap) if even else mix(DARK, LIGHT, swap)
        k = clamp(done - i)
        col = mix(MID, lit, k)
        d.rectangle([x0 + i * w, y0, x0 + (i + 1) * w, y1], fill=col + (A,))
    if lines:
        L = (255, 255, 255, int(A * 0.9))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        h = y1 - y0
        d.rectangle([x0, y0, x1, y1], outline=L, width=6)
        d.line([(cx, y0), (cx, y1)], fill=L, width=6)
        r = h * 0.17
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=L, width=6)
        bw, bh = (x1 - x0) * 0.15, h * 0.55
        d.rectangle([x0, cy - bh / 2, x0 + bw, cy + bh / 2], outline=L, width=6)
        d.rectangle([x1 - bw, cy - bh / 2, x1, cy + bh / 2], outline=L, width=6)
    return w


def mower(d, cx, cy, a, s=1.0, ang=0):
    """small top-down mower, facing down when ang=0"""
    A = int(255 * a)
    d.rounded_rectangle([cx - 46 * s, cy - 40 * s, cx + 46 * s, cy + 40 * s], radius=14 * s, fill=(230, 60, 60, A), outline=(255, 255, 255, A), width=4)
    d.rectangle([cx - 52 * s, cy + 30 * s, cx + 52 * s, cy + 48 * s], fill=(60, 60, 70, A))
    d.line([(cx - 30 * s, cy - 40 * s), (cx - 30 * s, cy - 90 * s)], fill=(40, 40, 50, A), width=int(8 * s))
    d.line([(cx + 30 * s, cy - 40 * s), (cx + 30 * s, cy - 90 * s)], fill=(40, 40, 50, A), width=int(8 * s))
    d.line([(cx - 34 * s, cy - 90 * s), (cx + 34 * s, cy - 90 * s)], fill=(40, 40, 50, A), width=int(10 * s))


def blades(d, x0, x1, ybase, hgt, lean, col, a, n=14, wob=0.0):
    """side view grass blades. lean: -1 (left) .. +1 (right)"""
    A = int(255 * a)
    step = (x1 - x0) / n
    for i in range(n):
        bx = x0 + step * (i + 0.5)
        l = lean + wob * math.sin(i * 1.7)
        tipx = bx + l * hgt * 0.75
        tipy = ybase - hgt * (1 - 0.45 * abs(l))
        d.polygon([(bx - 12, ybase), (bx + 12, ybase), (tipx, tipy)], fill=col + (A,))
    d.rectangle([x0 - 10, ybase, x1 + 10, ybase + 26], fill=(95, 65, 40, A))


def eye(d, cx, cy, a, s=1.0):
    A = int(255 * a)
    d.ellipse([cx - 60 * s, cy - 34 * s, cx + 60 * s, cy + 34 * s], fill=(255, 255, 255, A), outline=(20, 20, 20, A), width=5)
    d.ellipse([cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s], fill=(40, 110, 200, A))
    d.ellipse([cx - 10 * s, cy - 10 * s, cx + 10 * s, cy + 10 * s], fill=(10, 10, 10, A))


def sun(d, cx, cy, r, a, t):
    A = int(255 * a)
    for i in range(10):
        ang = t * 0.6 + i * math.pi / 5
        d.line([(cx + (r + 12) * math.cos(ang), cy + (r + 12) * math.sin(ang)), (cx + (r + 40) * math.cos(ang), cy + (r + 40) * math.sin(ang))], fill=YELLOW + (A,), width=8)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YELLOW + (A,))


def pop_pill(d, t, tt, s, y=1300, bg=YELLOW, fg=(0, 0, 0), size=54):
    b = back(seg(t, tt - 0.1, tt + 0.3))
    if b > 0.01:
        pill(d, W / 2, y, s, int(size * max(0.3, b)), bg, fg, alpha=255 * min(1, b))


def s1(im, t, D, ctx):
    d = BD(im)
    heads(d, "WHY THE", "STRIPES?", t, s1=110, s2=120)
    a = ease(seg(t, 0.1, 0.5))
    n = 8
    prog = clamp(seg(t, 0.3, D - 0.3))
    x0, y0, x1, y1 = 90, 620, W - 90, 1180
    w = pitch_top(d, x0, y0, x1, y1, n, prog, a)
    # mower moving down/up each stripe
    p = prog * n
    i = min(n - 1, int(p))
    f = p - i
    my = y0 + 40 + (y1 - y0 - 80) * (f if i % 2 == 0 else 1 - f)
    mower(d, x0 + (i + 0.5) * w, my, a, 0.8)
    pop_pill(d, t, kw(ctx, "w_looks", D * 0.8), "NOT JUST FOR LOOKS", y=1290, bg=RED, fg=WHITE)


def s2(im, t, D, ctx):
    d = BD(im)
    heads(d, "TWO TYPES", "OF GRASS?", t)
    a = ease(seg(t, 0.1, 0.5))
    cy = 860
    same = kw(ctx, "w_same", D * 0.75)
    m = ease(seg(t, same - 0.1, same + 0.6))
    for side, col in ((-1, LIGHT), (1, DARK)):
        cx = W / 2 + side * (240 - 60 * m)
        c = mix(col, MID, m)
        d.rounded_rectangle([cx - 190, cy - 190, cx + 190, cy + 190], radius=30, fill=c + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=6)
        for j in range(5):
            bx = cx - 140 + j * 70
            sw = math.sin(t * 2 + j) * 8
            d.polygon([(bx - 10, cy + 150), (bx + 10, cy + 150), (bx + sw, cy - 60)], fill=mix(c, (255, 255, 255), 0.15) + (int(255 * a),))
    no = kw(ctx, "w_no", D * 0.1)
    x = ease(seg(t, no, no + 0.35)) * (1 - ease(seg(t, same - 0.4, same)))
    if x > 0.01:
        r = 120 * x
        A = int(255 * x)
        d.line([(W / 2 - r, cy - r), (W / 2 + r, cy + r)], fill=RED + (A,), width=28)
        d.line([(W / 2 - r, cy + r), (W / 2 + r, cy - r)], fill=RED + (A,), width=28)
    pop_pill(d, t, same, "SAME GRASS", y=1200, bg=GREEN, fg=NAVY, size=64)


def s3(im, t, D, ctx):
    d = BD(im)
    heads(d, "THE SECRET:", "A ROLLER", t)
    a = ease(seg(t, 0.1, 0.5))
    x0, x1, yb = 100, W - 100, 1100
    rx = x0 + (x1 - x0) * ease(seg(t, 0.4, D - 0.4))
    A = int(255 * a)
    n = 16
    step = (x1 - x0) / n
    for i in range(n):
        bx = x0 + step * (i + 0.5)
        k = ease(clamp((rx - bx) / 80))
        lean = 0.9 * k
        tipx = bx + lean * 180 * 0.75
        tipy = yb - 220 * (1 - 0.45 * lean)
        col = mix(MID, LIGHT, k)
        d.polygon([(bx - 13, yb), (bx + 13, yb), (tipx, tipy)], fill=col + (A,))
    d.rectangle([x0 - 10, yb, x1 + 10, yb + 30], fill=(95, 65, 40, A))
    # roller
    r = 85
    cy = yb - r + 10
    d.ellipse([rx - r, cy - r, rx + r, cy + r], fill=(150, 155, 165, A), outline=(230, 230, 235, A), width=8)
    ang = rx / r
    d.line([(rx, cy), (rx + r * 0.8 * math.cos(ang), cy + r * 0.8 * math.sin(ang))], fill=(60, 60, 70, A), width=10)
    d.line([(rx, cy), (rx - 170, cy - 200)], fill=(60, 60, 70, A), width=14)
    # direction arrow
    ay = 640
    d.line([(W / 2 - 200, ay), (W / 2 + 180, ay)], fill=YELLOW + (A,), width=16)
    d.polygon([(W / 2 + 230, ay), (W / 2 + 170, ay - 40), (W / 2 + 170, ay + 40)], fill=YELLOW + (A,))
    pop_pill(d, t, kw(ctx, "w_bends", D * 0.4), "BENDS THE BLADES", y=1260)


def s4(im, t, D, ctx):
    d = BD(im)
    heads(d, "IT'S ALL", "ABOUT LIGHT", t)
    a = ease(seg(t, 0.1, 0.5))
    sun(d, W / 2, 610, 50, a, t)
    # viewer on the left, looking right
    eye(d, 110, 860, a, 0.9)
    aw = kw(ctx, "w_away", D * 0.1)
    dk = kw(ctx, "w_darker", D * 0.85)
    tw = kw(ctx, "w_towards", D * 0.7)
    # card 1: leaning away -> lighter
    k1 = ease(seg(t, aw - 0.1, aw + 0.4))
    k2 = ease(seg(t, tw - 0.1, tw + 0.4))
    for k, y, lean, col, lab, c2 in ((k1, 900, 0.8, LIGHT, "AWAY = LIGHTER", WHITE), (k2, 1190, -0.8, DARK, "TOWARDS = DARKER", (180, 180, 180))):
        if k < 0.01:
            continue
        x0 = 260 + (1 - k) * 80
        blades(d, x0, W - 90, y, 170, lean, col, k, n=11, wob=0.08)
        text(d, (x0 + (W - 90 - x0) / 2, y + 72), lab, 58, c2, stroke=6, alpha=255 * k)
    # reflected light rays to the eye from the light stripe
    if k1 > 0.01:
        lt = kw(ctx, "w_light", D * 0.4)
        r = ease(seg(t, lt - 0.3, lt + 0.3))
        if r > 0.01:
            A = int(200 * r * k1)
            for j in range(3):
                sx = 420 + j * 170
                d.line([(W / 2, 660), (sx, 800)], fill=YELLOW + (A,), width=6)
                ex = sx + (180 - sx) * r
                ey = 800 + (855 - 800) * r
                d.line([(sx, 800), (ex, ey)], fill=YELLOW + (A,), width=6)


def s5(im, t, D, ctx):
    d = BD(im)
    heads(d, "UP AND DOWN", "= STRIPES", t, s1=96)
    a = ease(seg(t, 0.1, 0.5))
    st = kw(ctx, "w_stripes", D * 0.35)
    prog = ease(seg(t, 0.3, st + 0.3))
    sw = kw(ctx, "w_swap", D * 0.9)
    ot = kw(ctx, "w_end", D * 0.65)
    swp = ease(seg(t, sw - 0.5, sw + 0.2))
    x0, y0, x1, y1 = 90, 620, W - 90, 1140
    w = pitch_top(d, x0, y0, x1, y1, 8, prog, a, swap=swp)
    if prog < 0.999:
        p = prog * 8
        i = min(7, int(p))
        f = p - i
        mower(d, x0 + (i + 0.5) * w, y0 + 40 + (y1 - y0 - 80) * (f if i % 2 == 0 else 1 - f), a, 0.7)
    # viewer walks from left end to right end
    e = ease(seg(t, ot - 0.3, sw))
    ex = 160 + (W - 320) * e
    eye(d, ex, 1240, a, 0.9)
    text(d, (ex, 1320), "YOU", 44, WHITE, stroke=6, alpha=255 * a)


def pattern_pitch(d, x0, y0, x1, y1, a, t):
    """checkerboard + circles = 'fancy pattern'"""
    A = int(255 * a)
    d.rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], radius=24, fill=(30, 70, 30, A))
    n, m = 8, 5
    w, h = (x1 - x0) / n, (y1 - y0) / m
    for i in range(n):
        for j in range(m):
            col = LIGHT if (i + j) % 2 == 0 else DARK
            d.rectangle([x0 + i * w, y0 + j * h, x0 + (i + 1) * w, y0 + (j + 1) * h], fill=col + (A,))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for r in (200, 140, 80):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=mix(LIGHT, (255, 255, 255), 0.3) + (int(A * 0.7),), width=22)


def s6(im, t, D, ctx):
    d = BD(im)
    heads(d, "THE TWIST:", "", t, s1=110)
    yt = kw(ctx, "w_2017", D * 0.2)
    y = back(seg(t, yt - 0.1, yt + 0.3))
    if y > 0.01:
        text(d, (W / 2, 450), "SINCE 2017", int(104 * max(0.3, y)), YELLOW, alpha=255 * min(1, y))
    a = ease(seg(t, 0.2, 0.6))
    x0, y0, x1, y1 = 90, 640, W - 90, 1140
    bt = kw(ctx, "w_bans", D * 0.45)
    sl = kw(ctx, "w_straight", D * 0.75)
    ch = ease(seg(t, sl - 0.2, sl + 0.4))
    if ch < 0.999:
        pattern_pitch(d, x0, y0, x1, y1, a * (1 - ch), t)
        x = ease(seg(t, bt - 0.05, bt + 0.3)) * (1 - ch)
        if x > 0.01:
            cx, cy, r = W / 2, 890, 220 * x
            A = int(255 * x)
            d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=RED + (A,), width=34)
            d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=RED + (A,), width=34)
    if ch > 0.001:
        pitch_top(d, x0, y0, x1, y1, 10, 1.0, a * ch)
    pop_pill(d, t, kw(ctx, "w_premier", D * 0.3), "PREMIER LEAGUE RULE", y=1260, bg=(120, 60, 200), fg=WHITE, size=52)


def s7(im, t, D, ctx):
    d = BD(im)
    heads(d, "THE REASON:", "OFFSIDE", t, c2=RED, s2=120)
    a = ease(seg(t, 0.1, 0.5))
    x0, y0, x1, y1 = 90, 600, W - 90, 1060
    w = pitch_top(d, x0, y0, x1, y1, 10, 1.0, a)
    A = int(255 * a)
    # defender & attacker as dots
    stripe = 6
    lx = x0 + stripe * w
    att_x = lx + 30 + 25 * math.sin(t * 1.5)
    d.ellipse([lx - 26 - 4, 760, lx + 26 - 4, 812], fill=(60, 120, 255, A), outline=(255, 255, 255, A), width=4)
    d.ellipse([att_x - 26, 900, att_x + 26, 952], fill=RED + (A,), outline=(255, 255, 255, A), width=4)
    paste_ball(im, x0 + 2.2 * w, 880, 24 * a, rotm(t * 2, t), shadow=False)
    d = BD(im)
    ln = kw(ctx, "w_lines", D * 0.45)
    k = ease(seg(t, ln - 0.1, ln + 0.5))
    if k > 0.01:
        yy = y0 + (y1 - y0) * k
        for yd in range(int(y0), int(yy), 36):
            d.line([(lx, yd), (lx, min(yy, yd + 20))], fill=YELLOW + (255,), width=8)
    # assistant referee on the touchline with a flag
    ax = lx
    player(im, ax, 1200, 0.6, (250, 210, 40), NAVY, "", t, alpha=A)
    d = BD(im)
    off = kw(ctx, "w_offside", D * 0.85)
    fl = ease(seg(t, off - 0.2, off + 0.2))
    fx, fy = ax + 70, 1130 - 120 * fl
    d.line([(ax + 50, 1170), (fx, fy)], fill=(230, 230, 230, A), width=8)
    d.polygon([(fx, fy), (fx + 70, fy + 10), (fx + 60, fy + 50), (fx, fy + 45)], fill=RED + (A,))
    d.polygon([(fx + 10, fy + 5), (fx + 40, fy + 8), (fx + 35, fy + 28), (fx + 8, fy + 25)], fill=YELLOW + (A,))
    if fl > 0.01:
        pill(d, W / 2 - 180, 1300, "OFFSIDE!", int(56 * max(0.3, back(seg(t, off - 0.1, off + 0.3)))), RED, WHITE, alpha=255 * fl)


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.75)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "FANCY PATTERNS", 92, alpha=255 * a)
    text(d, (W / 2, 450), "BACK?", 110, YELLOW, alpha=255 * a)
    sw = 0.5 + 0.5 * math.sin(t * 1.3)
    pitch_top(d, 140, 640, W - 140, 1080, 8, 1.0, 1.0, swap=sw)
    f_t = kw(ctx, "w_follow", D * 0.55)
    fa = back(seg(t, f_t - 0.1, f_t + 0.3)) * (1 - e)
    if fa > 0.01:
        p = 1 + 0.05 * math.sin(t * 8)
        cx, cy = W / 2, 1230
        bw, bh = 320 * fa * p, 115 * fa * p
        d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=bh / 2, fill=RED + (255,))
        if fa > 0.5:
            d.text((cx, cy + 4), "FOLLOW", font=font(int(56 * fa * p)), fill=WHITE, anchor="mm")
    if e > 0:
        text(d, (W / 2, 330 + (1 - e) * 40), "NOW YOU", 104, WHITE, alpha=255 * e)
        text(d, (W / 2, 445 + (1 - e) * 40), "KNOW WHY", 110, YELLOW, alpha=255 * e)
        pill(d, W / 2, 1230, "@footywhy", 60, (255, 255, 255), NAVY, alpha=255 * e)


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8]
KEYWORDS = {1: {"looks": "w_looks"}, 2: {"no": "w_no", "same": "w_same"}, 3: {"bends": "w_bends"},
            4: {"away": "w_away", "light": "w_light", "towards": "w_towards", "darker": "w_darker"},
            5: {"stripes": "w_stripes", "end": "w_end", "swap": "w_swap"},
            6: {"2017": "w_2017", "premier": "w_premier", "bans": "w_bans", "straight": "w_straight"},
            7: {"lines": "w_lines", "offside": "w_offside"}, 8: {"follow": "w_follow", "now": "w_now"}}
