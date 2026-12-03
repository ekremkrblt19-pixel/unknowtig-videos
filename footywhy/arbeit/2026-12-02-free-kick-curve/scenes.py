"""Why does a free kick bend in mid-air? (Magnus effect)"""
import math
from core import *
from lib import *
from PIL import Image, ImageDraw

TENNIS = (214, 230, 60)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def bez(p0, p1, p2, u):
    return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])


def dashed_path(d, p0, p1, p2, u_end, col, alpha, width=10):
    n = 40
    for i in range(n):
        a, b = i / n, (i + 0.55) / n
        if a > u_end:
            break
        b = min(b, u_end)
        d.line([bez(p0, p1, p2, a), bez(p0, p1, p2, b)], fill=col[:3] + (int(alpha),), width=width)


def arrow(d, x0, y0, x1, y1, col, a, w=16):
    ang = math.atan2(y1 - y0, x1 - x0)
    d.line([(x0, y0), (x1, y1)], fill=col[:3] + (int(a),), width=w)
    h = w * 2.6
    d.polygon([(x1 + math.cos(ang) * h * 0.6, y1 + math.sin(ang) * h * 0.6),
               (x1 + math.cos(ang + 2.4) * h, y1 + math.sin(ang + 2.4) * h),
               (x1 + math.cos(ang - 2.4) * h, y1 + math.sin(ang - 2.4) * h)], fill=col[:3] + (int(a),))


def spin_arrows(d, cx, cy, r, t, a, col=YELLOW):
    for i in range(3):
        st = (t * 140 + i * 120) % 360
        d.arc([cx - r, cy - r, cx + r, cy + r], st, st + 70, fill=col[:3] + (int(a),), width=14)
        e = math.radians(st + 70)
        tx, ty = cx + r * math.cos(e), cy + r * math.sin(e)
        dx, dy = -math.sin(e), math.cos(e)
        nx, ny = math.cos(e), math.sin(e)
        d.polygon([(tx + dx * 34, ty + dy * 34), (tx + nx * 22, ty + ny * 22), (tx - nx * 22, ty - ny * 22)], fill=col[:3] + (int(a),))


def s1(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 320 - (1 - a) * 50), "WHY DOES IT", 100, alpha=255 * a)
    text(d, (W / 2, 440 - (1 - a) * 50), "BEND?", 124, YELLOW, alpha=255 * a)
    p0, p1, p2 = (200, 1260), (1050, 980), (560, 620)
    u = ((t * 0.55) % 1.3) / 1.0
    u = min(1.0, u)
    dashed_path(d, p0, p1, p2, u, WHITE, 200 * a)
    bx, by = bez(p0, p1, p2, u)
    paste_ball(im, bx, by, 70 - 25 * u, rotm(t * 4, t * 6), shadow=False)
    sp = kw(ctx, "w_spin", D * 0.7)
    b = ease(seg(t, sp - 0.1, sp + 0.3))
    pill(BD(im), W / 2, 1320, "IT'S ALL ABOUT SPIN", 54, RED, WHITE, alpha=255 * b)


def s2(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 340), "IT'S NOT...", 104, alpha=255 * a)
    items = [("WIND", kw(ctx, "w_wind", D * 0.2), 720), ("LUCK", kw(ctx, "w_luck", D * 0.45), 930)]
    for lab, tt, y in items:
        k = back(seg(t, tt - 0.1, tt + 0.3))
        if k <= 0.01:
            continue
        al = 255 * min(1, k)
        d.rounded_rectangle([W / 2 - 300, y - 80, W / 2 + 300, y + 80], radius=40, fill=(10, 20, 40, int(210 * min(1, k))), outline=(255, 255, 255, int(120 * min(1, k))), width=3)
        if lab == "WIND":
            for j in range(3):
                yy = y - 35 + j * 35
                off = math.sin(t * 4 + j) * 14
                d.line([(W / 2 - 250 + off, yy), (W / 2 - 110 + off, yy)], fill=(170, 210, 255, int(al)), width=9)
        else:
            text(d, (W / 2 - 180, y), "7", 90, GREEN, stroke=5, alpha=al)
        text(d, (W / 2 + 70, y), lab, 80, WHITE, alpha=al)
        x = ease(seg(t, tt + 0.35, tt + 0.6))
        if x > 0:
            cx = W / 2 + 230
            r = 45 * x
            d.line([(cx - r, y - r), (cx + r, y + r)], fill=RED + (255,), width=16)
            d.line([(cx - r, y + r), (cx + r, y - r)], fill=RED + (255,), width=16)
    ph = kw(ctx, "w_physics", D * 0.75)
    b = back(seg(t, ph - 0.1, ph + 0.3))
    if b > 0.01:
        s = max(0.2, b)
        pill(d, W / 2, 1180, "PHYSICS!", int(84 * s), YELLOW, alpha=255 * min(1, b))


def s3(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330), "HIT IT", 100, alpha=255 * a)
    text(d, (W / 2, 445), "OFF-CENTRE", 100, YELLOW, alpha=255 * a)
    k = back(seg(t, 0.1, 0.6))
    cx, cy = W / 2, 900
    spin_t = kw(ctx, "w_spins", D * 0.3)
    sp = ease(seg(t, spin_t - 0.2, spin_t + 0.6))
    ang = sp * t * 5
    paste_ball(im, cx, cy, 200 * k, rotm(0.3, 0.2 + ang, ang * 0.3), shadow=False)
    d = BD(im)
    # boot strike marker (off-centre)
    ha = ease(seg(t, 0.4, 0.8)) * (1 - sp)
    if ha > 0:
        arrow(d, cx - 430, cy + 150, cx - 240, cy + 120, WHITE, 255 * ha, 18)
    # air dragged around
    da = ease(seg(t, kw(ctx, "w_drags", D * 0.65) - 0.1, kw(ctx, "w_drags", D * 0.65) + 0.4))
    if da > 0:
        spin_arrows(d, cx, cy, 290, t, 255 * da, (150, 210, 255))
        pill(d, W / 2, 1290, "AIR SPINS WITH IT", 52, (150, 210, 255), (10, 20, 40), alpha=255 * da)
    elif sp > 0:
        spin_arrows(d, cx, cy, 250, t, 255 * sp)


def s4(im, t, D, ctx):
    d = BD(im)
    cx, cy, R = W / 2, 900, 160
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330), "FAST AIR =", 100, alpha=255 * a)
    text(d, (W / 2, 445), "LOW PRESSURE", 96, YELLOW, alpha=255 * a)
    paste_ball(im, cx, cy, R, rotm(0.2, t * 5, 0.1), shadow=False)
    d = BD(im)
    spin_arrows(d, cx, cy, R + 40, t, 180)
    # streamlines: top fast, bottom slow (air moves right to left relative to ball)
    for side, spd, col, n in ((-1, 520, YELLOW, 5), (1, 160, (150, 210, 255), 3)):
        for i in range(n):
            ph = ((t * spd + i * (1100 / n)) % 1100) - 50
            x = W - ph
            y = cy + side * (R + 110 + (i % 2) * 40)
            ln = 120 if side < 0 else 70
            al = 220 * a * min(1, ph / 150, (1100 - ph) / 150) if 0 < ph < 1100 else 0
            if al > 0:
                d.line([(x, y), (x + ln, y)], fill=col[:3] + (int(al),), width=10)
    fa = ease(seg(t, kw(ctx, "w_faster", D * 0.15) - 0.1, kw(ctx, "w_faster", D * 0.15) + 0.3))
    pill(d, W / 2, cy - R - 225 + 50, "FAST", 44, YELLOW, alpha=255 * fa)
    la = ease(seg(t, kw(ctx, "w_lower", D * 0.75) - 0.1, kw(ctx, "w_lower", D * 0.75) + 0.3))
    pill(d, W / 2, cy + R + 230, "SLOW = HIGHER PRESSURE", 44, (150, 210, 255), (10, 20, 40), alpha=255 * la)


def s5(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330), "PUSHED", 104, alpha=255 * a)
    text(d, (W / 2, 445), "SIDEWAYS", 110, YELLOW, alpha=255 * a)
    push = ease(seg(t, 0.3, 1.4))
    cx, cy = W / 2 - 120 + 240 * push, 830
    paste_ball(im, cx, cy, 130, rotm(0.2, t * 5, 0.1), shadow=False)
    d = BD(im)
    arrow(d, cx - 380, cy, cx - 190, cy, RED, 255 * ease(seg(t, 0.2, 0.5)) * (1 - 0.6 * push), 22)
    m = kw(ctx, "w_magnus", D * 0.45)
    ma = ease(seg(t, m - 0.1, m + 0.3))
    pill(d, W / 2, 1100, "THE MAGNUS EFFECT", 62, YELLOW, alpha=255 * ma)
    y = kw(ctx, "w_1852", D * 0.85)
    ya = back(seg(t, y - 0.1, y + 0.3))
    if ya > 0.01:
        text(d, (W / 2, 1260), "1852", int(110 * max(0.3, ya)), WHITE, alpha=255 * min(1, ya))


def tennis(im, cx, cy, r, t):
    d = BD(im)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TENNIS + (255,), outline=(120, 140, 20, 255), width=4)
    o = math.sin(t * 6) * r * 0.25
    d.arc([cx - r * 1.6 + o, cy - r, cx - r * 0.2 + o, cy + r], 300, 60, fill=(255, 255, 255, 255), width=6)
    d.arc([cx + r * 0.2 + o, cy - r, cx + r * 1.6 + o, cy + r], 120, 240, fill=(255, 255, 255, 255), width=6)


def racket(d, cx, cy, ang, a):
    c, s = math.cos(ang), math.sin(ang)
    def P(x, y):
        return (cx + x * c - y * s, cy + x * s + y * c)
    hx, hy = P(0, -170)
    d.line([P(0, 0), P(0, -95)], fill=(150, 100, 60, int(a)), width=26)
    pts = [P(70 * math.cos(q), -170 + 95 * math.sin(q)) for q in [i * 2 * math.pi / 30 for i in range(31)]]
    d.line(pts, fill=(230, 230, 235, int(a)), width=12)
    for k in range(-2, 3):
        d.line([P(k * 25, -255), P(k * 25, -85)], fill=(230, 230, 235, int(a * 0.5)), width=3)
        d.line([P(-60, -170 + k * 30), P(60, -170 + k * 30)], fill=(230, 230, 235, int(a * 0.5)), width=3)


def s6(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    nt = kw(ctx, "w_newton", D * 0.15)
    na = ease(seg(t, nt - 0.1, nt + 0.3))
    text(d, (W / 2, 330), "ISAAC NEWTON", 96, alpha=255 * a)
    text(d, (W / 2, 445), "SAW IT FIRST", 96, YELLOW, alpha=255 * a)
    # racket swing + curving tennis ball
    sw = math.sin(t * 2.4) * 0.5
    racket(d, 260, 1180, -0.5 + sw, 255 * a)
    u = (t * 0.6) % 1
    bx, by = bez((330, 900), (980, 1000), (820, 640), u)
    tennis(im, bx, by, 42, t)
    d = BD(im)
    y = kw(ctx, "w_1672", D * 0.35)
    ya = back(seg(t, y - 0.1, y + 0.3))
    if ya > 0.01:
        text(d, (W / 2 + 150, 1180), "1672", int(110 * max(0.3, ya)), WHITE, alpha=255 * min(1, ya))
    c = kw(ctx, "w_cambridge", D * 0.8)
    ca = ease(seg(t, c - 0.1, c + 0.3))
    pill(d, W / 2, 1300, "TENNIS IN CAMBRIDGE", 50, TENNIS, alpha=255 * ca)


def s7(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 320), "ROBERTO CARLOS", 92, YELLOW, alpha=255 * a)
    text(d, (W / 2, 430), "vs FRANCE, 1997", 80, WHITE, alpha=255 * a)
    # pitch strip
    d.rectangle([60, 560, W - 60, 1330], fill=(46, 126, 54, int(255 * a)))
    for i in range(6):
        if i % 2:
            d.rectangle([60, 560 + i * 128, W - 60, 560 + (i + 1) * 128], fill=(52, 140, 60, int(255 * a)))
    gx0, gx1, gy = W / 2 - 200, W / 2 + 200, 640
    d.rectangle([gx0, gy - 60, gx1, gy], outline=(250, 250, 250, int(255 * a)), width=10)
    for i in range(1, 10):
        d.line([(gx0 + i * 40, gy - 60), (gx0 + i * 40, gy)], fill=(220, 230, 240, int(80 * a)), width=2)
    d.line([(60, gy), (W - 60, gy)], fill=(235, 235, 235, int(255 * a)), width=5)
    # wall
    for i in range(4):
        wx = W / 2 - 60 + i * 50
        d.ellipse([wx - 20, 1000, wx + 20, 1040], fill=(30, 60, 160, int(255 * a)))
    # ball boy beside the post (ducks at "ducked")
    du = kw(ctx, "w_ducked", D * 0.55)
    dk = ease(seg(t, du - 0.15, du + 0.25))
    bbx, bby = W - 170, gy + 40 + 50 * dk
    d.ellipse([bbx - 26, bby - 26, bbx + 26, bby + 26], fill=(240, 200, 160, int(255 * a)))
    d.rounded_rectangle([bbx - 32, bby + 24, bbx + 32, bby + 110 - 50 * dk], radius=16, fill=(230, 230, 230, int(255 * a)))
    pa = ease(seg(t, du - 0.1, du + 0.3))
    pill(d, bbx - 40, bby + 170, "BALL BOY", 34, WHITE, (10, 20, 40), alpha=255 * pa)
    # shot: starts bottom-left, swings wide right, bends back into net
    p0, p1, p2 = (380, 1250), (1350, 900), (gx1 - 50, gy - 25)
    st = kw(ctx, "w_ball", D * 0.35) - 1.0
    u = ease(seg(t, st, kw(ctx, "w_net", D * 0.85)))
    if t > st - 0.3:
        dashed_path(d, p0, p1, p2, u, YELLOW, 230)
    bx, by = bez(p0, p1, p2, u)
    paste_ball(im, bx, by, 34 - 12 * u, rotm(t * 5, t * 7), shadow=False)
    d = BD(im)
    n = kw(ctx, "w_net", D * 0.85)
    ga = back(seg(t, n, n + 0.35))
    if ga > 0.01:
        pill(d, W / 2, 800, "GOAL!", int(80 * max(0.3, ga)), GREEN, (10, 20, 40), alpha=255 * min(1, ga))


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.75)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "WHO BENDS", 100, alpha=255 * a)
    text(d, (W / 2, 450), "IT BETTER?", 104, YELLOW, alpha=255 * a)
    u = (t * 0.5) % 1
    bx, by = bez((200, 1000), (1000, 900), (700, 620), u)
    paste_ball(im, bx, by, 80, rotm(t * 3, t * 5), shadow=False)
    d = BD(im)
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
        pill(d, W / 2, 1230, "@footywhy", 60, (255, 255, 255), (10, 20, 40), alpha=255 * e)


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8]
KEYWORDS = {1: {"spin": "w_spin"}, 2: {"wind": "w_wind", "luck": "w_luck", "physics": "w_physics"},
            3: {"spins": "w_spins", "drags": "w_drags"}, 4: {"faster": "w_faster", "lower": "w_lower"},
            5: {"magnus": "w_magnus", "1852": "w_1852"}, 6: {"newton": "w_newton", "1672": "w_1672", "cambridge": "w_cambridge"},
            7: {"ducked": "w_ducked", "ball": "w_ball", "net": "w_net"}, 8: {"follow": "w_follow", "now": "w_now"}}
