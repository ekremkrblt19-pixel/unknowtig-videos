"""Why is Arsenal called the Gunners?"""
import math
from core import *
from lib import *

NAVY = (10, 20, 40)
ARS = (219, 0, 7)
BRICK = (150, 70, 50)
BRASS = (225, 180, 70)
IRON = (70, 74, 84)
RIVER = (70, 140, 220)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def heads(d, l1, l2, t, c2=YELLOW, s1=100, s2=104):
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330 - (1 - a) * 50), l1, s1, alpha=255 * a)
    if l2:
        text(d, (W / 2, 445 - (1 - a) * 50), l2, s2, c2, alpha=255 * a)
    return a


def pop_pill(d, t, tt, s, y=1290, bg=YELLOW, fg=(0, 0, 0), size=54):
    b = back(seg(t, tt - 0.1, tt + 0.3))
    if b > 0.01:
        pill(d, W / 2, y, s, int(size * max(0.3, b)), bg, fg, alpha=255 * min(1, b))


def rot(pts, cx, cy, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def cannon(d, cx, cy, s, ang, a, col=IRON, recoil=0.0):
    """side-view cannon; (cx,cy) = wheel hub; ang = barrel elevation (rad, up positive)"""
    A = int(255 * a)
    e = -ang
    off = -recoil * 30 * s
    barrel = [(off - 90 * s, -34 * s), (off + 230 * s, -22 * s), (off + 230 * s, 22 * s), (off - 90 * s, 34 * s)]
    d.polygon(rot(barrel, cx, cy - 20 * s, e), fill=col + (A,))
    # muzzle ring + breech knob
    mz = rot([(off + 222 * s, -30 * s), (off + 244 * s, -30 * s), (off + 244 * s, 30 * s), (off + 222 * s, 30 * s)], cx, cy - 20 * s, e)
    d.polygon(mz, fill=BRASS + (A,))
    kx, ky = rot([(off - 108 * s, 0)], cx, cy - 20 * s, e)[0]
    d.ellipse([kx - 24 * s, ky - 24 * s, kx + 24 * s, ky + 24 * s], fill=col + (A,))
    # carriage
    d.polygon([(cx - 120 * s, cy + 20 * s), (cx + 40 * s, cy - 30 * s), (cx + 70 * s, cy + 30 * s), (cx - 120 * s, cy + 50 * s)], fill=(120, 80, 45, A))
    # wheel
    r = 70 * s
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(90, 60, 35, A), width=int(14 * s) + 1)
    for i in range(6):
        g = i * math.pi / 3
        d.line([(cx, cy), (cx + r * math.cos(g), cy + r * math.sin(g))], fill=(90, 60, 35, A), width=int(8 * s) + 1)
    d.ellipse([cx - 14 * s, cy - 14 * s, cx + 14 * s, cy + 14 * s], fill=BRASS + (A,))
    tip = rot([(off + 250 * s, 0)], cx, cy - 20 * s, e)[0]
    return tip


def factory(d, x0, y0, x1, y1, a, t, smoke=True):
    A = int(255 * a)
    # chimneys
    for i, cxx in enumerate((x0 + 90, x1 - 110)):
        d.rectangle([cxx - 28, y0 - 150, cxx + 28, y0 + 40], fill=(120, 55, 40, A))
        if smoke:
            for j in range(4):
                ph = (t * 0.5 + j * 0.25 + i * 0.13) % 1.0
                r = 16 + 26 * ph
                sx = cxx + 50 * ph + 8 * math.sin(t * 2 + j)
                sy = y0 - 165 - 80 * ph
                d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(200, 200, 210, int(A * 0.6 * (1 - ph))))
    # sawtooth roof
    n = 5
    w = (x1 - x0) / n
    for i in range(n):
        d.polygon([(x0 + i * w, y0 + 60), (x0 + (i + 1) * w, y0 + 60), (x0 + (i + 1) * w, y0)], fill=(90, 95, 110, A))
    d.rectangle([x0, y0 + 60, x1, y1], fill=BRICK + (A,))
    # windows
    for i in range(n):
        for j in range(2):
            wx = x0 + i * w + w * 0.25
            wy = y0 + 100 + j * 90
            d.rectangle([wx, wy, wx + w * 0.5, wy + 55], fill=(255, 220, 120, int(A * 0.85)))
    return w


def shell(d, cx, cy, s, a):
    A = int(255 * a)
    d.rectangle([cx - 20 * s, cy - 30 * s, cx + 20 * s, cy + 40 * s], fill=BRASS + (A,))
    d.pieslice([cx - 20 * s, cy - 70 * s, cx + 20 * s, cy + 10 * s], 180, 360, fill=(170, 170, 180, A))
    d.rectangle([cx - 20 * s, cy - 32 * s, cx + 20 * s, cy - 28 * s], fill=(170, 170, 180, A))


def s1(im, t, D, ctx):
    d = BD(im)
    heads(d, "WHY \"THE", "GUNNERS\"?", t, c2=ARS, s1=108, s2=118)
    a = ease(seg(t, 0.1, 0.5))
    fire = 1.0
    ph = seg(t, fire, fire + 2.0)
    rec = math.exp(-((t - fire) * 6)) if t > fire else 0.0
    tip = cannon(d, 260, 1080, 1.1, 0.5, a, recoil=rec)
    # muzzle flash
    fl = ease(seg(t, fire - 0.05, fire + 0.05)) * (1 - ease(seg(t, fire + 0.1, fire + 0.5)))
    if fl > 0.01:
        r = 70 * fl
        d.ellipse([tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r], fill=(255, 200, 80, int(230 * fl)))
    if t > fire:
        bx = tip[0] + (W - 250 - tip[0]) * ph
        by = tip[1] - 380 * math.sin(math.pi * ph * 0.9) + 60 * ph
        paste_ball(im, bx, by, 50 * a, rotm(t * 4, t * 2), shadow=False)
    d = BD(im)
    pop_pill(d, t, kw(ctx, "w_factory", D * 0.8), "A WEAPONS FACTORY", bg=ARS, fg=WHITE)


def s2(im, t, D, ctx):
    d = BD(im)
    heads(d, "SHOOTING", "AT GOAL?", t)
    a = ease(seg(t, 0.1, 0.5))
    if a > 0.01:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        goal_frame(BD(L), W / 2, 870)
        if a < 0.999:
            L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(L)
    k = seg(t, 0.2, 1.4)
    bx = W / 2 + 200 - 120 * k
    by = 1250 - 380 * ease(k)
    paste_ball(im, bx, by, 44 * a, rotm(t * 5, t), shadow=False)
    d = BD(im)
    no = kw(ctx, "w_no", D * 0.1)
    x = ease(seg(t, no, no + 0.35))
    if x > 0.01:
        r = 150 * x
        A = int(255 * x)
        cx, cy = W / 2, 870
        d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=RED + (A,), width=30)
        d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=RED + (A,), width=30)
    pop_pill(d, t, kw(ctx, "w_real", D * 0.8), "THE GUNS WERE REAL", bg=ARS, fg=WHITE, size=58)


def s3(im, t, D, ctx):
    d = BD(im)
    yr = kw(ctx, "w_1886", 0.3)
    y = back(seg(t, yr - 0.1, yr + 0.3))
    if y > 0.01:
        text(d, (W / 2, 340), "1886", int(140 * max(0.3, y)), YELLOW, alpha=255 * min(1, y))
    text(d, (W / 2, 470), "WOOLWICH, LONDON", 64, WHITE, alpha=255 * ease(seg(t, 0.3, 0.7)))
    a = ease(seg(t, 0.1, 0.5))
    factory(d, 120, 760, W - 120, 1060, a, t)
    ro = kw(ctx, "w_royal", D * 0.35)
    ra = ease(seg(t, ro - 0.1, ro + 0.3))
    if ra > 0.01:
        d.rounded_rectangle([W / 2 - 270, 650, W / 2 + 270, 730], radius=16, fill=(30, 30, 40, int(255 * ra)))
        text(d, (W / 2, 690), "ROYAL ARSENAL", 52, BRASS, stroke=4, alpha=255 * ra)
    tm = kw(ctx, "w_team", D * 0.85)
    for i in range(3):
        k = ease(seg(t, tm - 0.6 + i * 0.12, tm + i * 0.12))
        if k > 0.01:
            player(im, 330 + i * 210, 1130 - (1 - k) * 40, 0.42, ARS, WHITE, "", t + i, alpha=int(255 * k))


def s4(im, t, D, ctx):
    d = BD(im)
    heads(d, "WEAPONS &", "AMMUNITION", t, c2=BRASS, s2=96)
    a = ease(seg(t, 0.1, 0.5))
    A = int(255 * a)
    # conveyor with shells
    y = 900
    d.rounded_rectangle([80, y + 50, W - 80, y + 90], radius=20, fill=(50, 52, 60, A))
    for i in range(12):
        gx = 110 + i * 80
        d.ellipse([gx - 14, y + 56, gx + 14, y + 84], fill=(110, 110, 120, A))
    wp = kw(ctx, "w_weapons", 0.5)
    for i in range(8):
        sx = 80 + ((i * 130 + t * 160) % (W - 100))
        k = a * ease(seg(t, wp - 0.2 + i * 0.05, wp + 0.3 + i * 0.05))
        e = min(1, (sx - 80) / 80, (W - 80 - sx) / 80)
        if k * e > 0.01:
            shell(d, sx, y, 1.0, k * max(0, e))
    cannon(d, W / 2 + 180, 740, 0.7, 0.15, a)
    wk = kw(ctx, "w_worked", D * 0.75)
    k = ease(seg(t, wk - 0.4, wk + 0.2))
    if k > 0.01:
        player(im, 300, 1170, 0.5, ARS, WHITE, "", t, alpha=int(255 * k))
        d = BD(im)
        pill(d, 640, 1200, "WORKED THERE", int(50 * max(0.4, back(seg(t, wk - 0.1, wk + 0.3)))), YELLOW, NAVY, alpha=255 * k)


def sundial(d, cx, cy, r, a, t):
    A = int(255 * a)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(235, 225, 200, A), outline=BRASS + (A,), width=8)
    for i in range(12):
        g = math.pi + i * math.pi / 11
        d.line([(cx + r * 0.78 * math.cos(g), cy + r * 0.78 * math.sin(g)), (cx + r * 0.92 * math.cos(g), cy + r * 0.92 * math.sin(g))], fill=(60, 50, 40, A), width=5)
    d.polygon([(cx - 8, cy), (cx + 8, cy), (cx, cy - r * 0.55)], fill=(60, 50, 40, A))
    g = math.pi * (1.15 + 0.7 * ((t * 0.12) % 1.0))
    d.line([(cx, cy), (cx + r * 0.75 * math.cos(g), cy + r * 0.75 * math.sin(g))], fill=(40, 40, 50, int(A * 0.6)), width=10)


def s5(im, t, D, ctx):
    d = BD(im)
    text(d, (W / 2, 320 - (1 - ease(seg(t, 0.05, 0.45))) * 50), "FIRST NAME:", 96, alpha=255 * ease(seg(t, 0.05, 0.45)))
    ro = kw(ctx, "w_became", D * 0.8)
    sw = ease(seg(t, ro - 0.1, ro + 0.5))
    dl = kw(ctx, "w_dial", 0.9)
    da = ease(seg(t, dl - 0.1, dl + 0.3)) * (1 - sw)
    if da > 0.01:
        text(d, (W / 2, 445), "DIAL SQUARE", int(110 * max(0.4, back(seg(t, dl - 0.1, dl + 0.3)))), YELLOW, alpha=255 * da)
    if sw > 0.01:
        text(d, (W / 2, 445 + (1 - sw) * 40), "ROYAL ARSENAL", 104, ARS, alpha=255 * sw)
    a = ease(seg(t, 0.1, 0.5))
    A = int(255 * a)
    # gate with sundial on top
    gx0, gx1, gy = 240, W - 240, 820
    d.rectangle([gx0, gy, gx1, 1200], fill=BRICK + (A,))
    d.polygon([(gx0 - 30, gy), (W / 2, gy - 90), (gx1 + 30, gy)], fill=(120, 55, 40, A))
    d.rounded_rectangle([W / 2 - 130, 960, W / 2 + 130, 1200], radius=0, fill=(40, 30, 25, A))
    d.pieslice([W / 2 - 130, 830, W / 2 + 130, 1090], 180, 360, fill=(40, 30, 25, A))
    for i in range(5):
        bx = W / 2 - 104 + i * 52
        d.line([(bx, 900 if i in (0, 4) else 880), (bx, 1200)], fill=(110, 110, 120, A), width=8)
    sd = kw(ctx, "w_sundial", D * 0.35)
    k = back(seg(t, sd - 0.2, sd + 0.3))
    if k > 0.01:
        sundial(d, W / 2, 700, 110 * max(0.2, k), min(1, k) * a, t)
        ar = ease(seg(t, sd, sd + 0.4))
        if ar > 0.01:
            AA = int(255 * ar)
            d.line([(W / 2 + 330, 640), (W / 2 + 160, 690)], fill=YELLOW + (AA,), width=12)
            d.polygon([(W / 2 + 130, 700), (W / 2 + 175, 660), (W / 2 + 190, 710)], fill=YELLOW + (AA,))
            text(d, (W / 2 + 330, 600), "SUNDIAL", 46, YELLOW, stroke=6, alpha=AA)


def s6(im, t, D, ctx):
    d = BD(im)
    heads(d, "THE CANNON", "", t, s1=104)
    yt = kw(ctx, "w_1888", D * 0.8)
    y = back(seg(t, yt - 0.1, yt + 0.3))
    if y > 0.01:
        text(d, (W / 2, 450), "SINCE 1888", int(110 * max(0.3, y)), YELLOW, alpha=255 * min(1, y))
    cn = kw(ctx, "w_cannon", D * 0.2)
    k = ease(seg(t, cn - 0.5, cn + 0.3))
    A = int(255 * k)
    cx, cy = W / 2, 930
    # glowing medallion behind (generic, no club crest)
    r = 330 * (0.6 + 0.4 * k) * (1 + 0.02 * math.sin(t * 3))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(ARS[0], ARS[1], ARS[2], int(A * 0.9)), outline=BRASS + (A,), width=14)
    if k > 0.01:
        cannon(d, cx - 40, cy + 90, 1.05 * (0.7 + 0.3 * k), 0.05 * math.sin(t), k, col=BRASS)
    pop_pill(d, t, kw(ctx, "w_badge", D * 0.6), "ON THE CLUB BADGE", y=1300, bg=WHITE, fg=NAVY)


def s7(im, t, D, ctx):
    d = BD(im)
    heads(d, "THE TWIST:", "", t, s1=110)
    yt = kw(ctx, "w_1913", D * 0.15)
    y = back(seg(t, yt - 0.1, yt + 0.3))
    if y > 0.01:
        text(d, (W / 2, 450), "1913", int(120 * max(0.3, y)), YELLOW, alpha=255 * min(1, y))
    a = ease(seg(t, 0.2, 0.6))
    A = int(255 * a)
    # stylised London map: river Thames
    pts = [(60 + i * 24, 900 + 60 * math.sin(i * 0.22) + 30 * math.sin(i * 0.61)) for i in range(41)]
    d.line(pts, fill=RIVER + (A,), width=34, joint="curve")
    text(d, (230, 990), "THAMES", 40, RIVER, stroke=5, alpha=A)
    wx, wy = 820, 1080
    hx, hy = 330, 700
    d.ellipse([wx - 22, wy - 22, wx + 22, wy + 22], fill=WHITE + (A,))
    text(d, (wx - 40, wy + 60), "WOOLWICH", 46, WHITE, stroke=6, alpha=A)
    hb = kw(ctx, "w_highbury", D * 0.35)
    hk = ease(seg(t, hb - 0.1, hb + 0.3))
    if hk > 0.01:
        d.ellipse([hx - 26, hy - 26, hx + 26, hy + 26], fill=ARS + (int(255 * hk),), outline=WHITE + (int(255 * hk),), width=5)
        text(d, (hx, hy - 60), "HIGHBURY", 50, WHITE, stroke=6, alpha=255 * hk)
        text(d, (hx, hy + 56), "NORTH LONDON", 34, YELLOW, stroke=5, alpha=255 * hk)
    # dashed route
    mv = ease(seg(t, hb - 0.6, hb + 0.6))
    def route(u):
        mx, my = (wx + hx) / 2 + 160, (wy + hy) / 2
        return ((1 - u) ** 2 * wx + 2 * (1 - u) * u * mx + u * u * hx, (1 - u) ** 2 * wy + 2 * (1 - u) * u * my + u * u * hy)
    n = 24
    for i in range(n):
        u0, u1 = i / n, (i + 0.5) / n
        if u0 < mv:
            p0, p1 = route(u0), route(min(u1, mv))
            d.line([p0, p1], fill=YELLOW + (A,), width=10)
    # cannon travels along the route once "kept"
    kp = kw(ctx, "w_kept", D * 0.85)
    fc = kw(ctx, "w_factory", D * 0.7)
    fk = ease(seg(t, fc - 0.2, fc + 0.3))
    if fk > 0.01:
        FA = int(255 * fk)
        fx0, fy0 = wx + 80, wy - 40
        d.rectangle([fx0 + 20, fy0 - 70, fx0 + 44, fy0], fill=(120, 55, 40, FA))
        for i in range(3):
            d.polygon([(fx0 + i * 50, fy0 + 20), (fx0 + (i + 1) * 50, fy0 + 20), (fx0 + (i + 1) * 50, fy0)], fill=(90, 95, 110, FA))
        d.rectangle([fx0, fy0 + 20, fx0 + 150, fy0 + 90], fill=BRICK + (FA,))
        for i in range(3):
            d.rectangle([fx0 + 14 + i * 48, fy0 + 38, fx0 + 38 + i * 48, fy0 + 62], fill=(255, 220, 120, FA))
    ck = ease(seg(t, kp - 0.4, kp + 0.4))
    if ck > 0.01:
        px, py = route(ck)
        cannon(d, px + 140 * ck, py + 10, 0.5, 0.3, min(1, ck * 3))
    pop_pill(d, t, kp, "KEPT THE GUNS", y=1290, bg=ARS, fg=WHITE, size=60)


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.75)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "NEXT CLUB", 96, alpha=255 * a)
    text(d, (W / 2, 450), "NICKNAME?", 110, YELLOW, alpha=255 * a)
    cannon(d, W / 2 - 60, 1010, 1.0, 0.35 + 0.05 * math.sin(t * 2), 1.0)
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
KEYWORDS = {1: {"factory": "w_factory"}, 2: {"no": "w_no", "real": "w_real"},
            3: {"1886": "w_1886", "royal": "w_royal", "team": "w_team"},
            4: {"weapons": "w_weapons", "worked": "w_worked"},
            5: {"dial": "w_dial", "sundial": "w_sundial", "became": "w_became"},
            6: {"cannon": "w_cannon", "badge": "w_badge", "1888": "w_1888"},
            7: {"1913": "w_1913", "highbury": "w_highbury", "factory": "w_factory", "kept": "w_kept"},
            8: {"follow": "w_follow", "now": "w_now"}}
