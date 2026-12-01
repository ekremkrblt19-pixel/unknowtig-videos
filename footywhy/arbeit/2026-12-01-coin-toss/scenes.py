"""Why was a Euro semi-final decided by a coin toss? (Italy v USSR, Naples 1968)"""
import math
from core import *
from lib import *
from PIL import Image, ImageDraw

ITA = (30, 100, 210)
USSR = (210, 40, 40)
COIN = (232, 190, 80)
COIN_D = (170, 128, 40)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def coin(im, cx, cy, r, phase, face="?", alpha=1.0):
    """3D-ish coin flipping around horizontal axis; phase in radians"""
    if r < 3 or alpha <= 0.01:
        return
    sq = math.cos(phase)
    h = max(0.06, abs(sq))
    L = Image.new("RGBA", (int(r * 2.6), int(r * 2.6)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    c = L.width / 2
    ry = r * h
    edge = r * 0.14 * math.sqrt(max(0, 1 - h * h)) + 4
    # edge (thickness)
    d.ellipse([c - r, c - ry + edge, c + r, c + ry + edge], fill=COIN_D + (255,))
    d.rectangle([c - r, c, c + r, c + edge], fill=COIN_D + (255,))
    d.ellipse([c - r, c - ry, c + r, c + ry], fill=COIN + (255,), outline=(255, 230, 150, 255), width=max(2, int(r * 0.05)))
    ir = r * 0.78
    d.ellipse([c - ir, c - ir * h, c + ir, c + ir * h], outline=COIN_D + (255,), width=max(2, int(r * 0.04)))
    if h > 0.35:
        f = font(int(r * 0.9))
        tl = Image.new("RGBA", (int(r * 2), int(r * 2)), (0, 0, 0, 0))
        shown = face if face != "?" else ("H" if sq >= 0 else "T")
        ImageDraw.Draw(tl).text((r, r), shown, font=f, fill=COIN_D + (255,), anchor="mm")
        tl = tl.resize((tl.width, max(1, int(tl.height * h))))
        L.alpha_composite(tl, (int(c - r), int(c - tl.height / 2)))
    # shine
    d.chord([c - r * 0.8, c - ry * 0.8, c + r * 0.2, c + ry * 0.2], 200, 300, fill=(255, 255, 255, 50))
    if alpha < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(L, (int(cx - c), int(cy - c)))


def checkmark(d, cx, cy, r, k, col=GREEN):
    if k <= 0.01:
        return
    r = r * k
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255), width=max(2, int(r * 0.22)), joint="curve")


def s1(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 310 - (1 - a) * 50), "DECIDED BY", 100, alpha=255 * a)
    text(d, (W / 2, 430 - (1 - a) * 50), "A COIN TOSS?", 108, COIN, alpha=255 * a)
    k = back(seg(t, 0.1, 0.6))
    hop = abs(math.sin(t * 2.0)) * 160
    coin(im, W / 2, 940 - hop, 210 * k, t * 7)
    d = BD(im)
    sh = 1 - hop / 300
    d.ellipse([W / 2 - 170 * sh, 1170, W / 2 + 170 * sh, 1200], fill=(0, 0, 0, int(110 * k)))
    rl = kw(ctx, "w_really", D * 0.7)
    b = back(seg(t, rl - 0.1, rl + 0.3))
    if b > 0.01:
        pill(d, W / 2, 1290, "TRUE STORY · EURO 1968", int(52 * min(1.1, b)), RED, WHITE, alpha=255 * min(1, b))


def s2(im, t, D, ctx):
    d = BD(im)
    rows = [("w_no1", 0.0, "PENALTY SHOOTOUT"), ("w_no2", 1.6, "SECOND CHANCE")]
    t1 = kw(ctx, "w_penalty", 0.25) - 0.25
    t2 = kw(ctx, "w_second", 1.9) - 0.3
    for i, (tt, label) in enumerate([(t1, "PENALTY SHOOTOUT"), (t2, "SECOND CHANCE")]):
        a = ease(seg(t, tt, tt + 0.4))
        y = 380 + i * 170
        d.rounded_rectangle([110, y - 65, W - 110, y + 65], radius=36, fill=(10, 20, 40, int(200 * a)), outline=(255, 255, 255, int(90 * a)), width=3)
        text(d, (W / 2 + 40, y), label, 60, alpha=255 * a)
        xk = back(seg(t, tt + 0.3, tt + 0.6))
        if xk > 0.01:
            cx, cy, r = 200, y, 38 * min(1.1, xk)
            d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=RED + (255,), width=16)
            d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=RED + (255,), width=16)
    jt = kw(ctx, "w_just", D * 0.63)
    k = 0.45 * ease(seg(t, 0.1, 0.6)) + 0.55 * back(seg(t, jt - 0.1, jt + 0.4))
    coin(im, W / 2, 1000 + 15 * math.sin(t * 2.5), 170 * k, t * 6 if t < jt + 0.6 else (jt + 0.6) * 6 + (t - jt - 0.6) * 2.5)
    d = BD(im)
    b = ease(seg(t, jt + 0.2, jt + 0.6))
    text(d, (W / 2, 1270), "JUST A COIN", 72, COIN, alpha=255 * b)


def s3(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 320 - (1 - a) * 40), "NAPLES", 110, alpha=255 * a)
    jn = kw(ctx, "w_june", 0.6)
    pill(d, W / 2, 450, "JUNE 1968", 64, YELLOW, alpha=255 * ease(seg(t, jn - 0.1, jn + 0.3)))
    it = kw(ctx, "w_italy", 2.6)
    b = ease(seg(t, 0.5, 1.0))
    af = kw(ctx, "w_after", D * 0.55)
    m = ease(seg(t, af, kw(ctx, "w_minutes", af + 1.2)))
    minute = f"{int(90 + 30 * m)}'" if t > af else "90'"
    if b > 0:
        scoreboard(d, W / 2, 760, "ITALY", 0, 0, "USSR", minute, b, ITA, USSR)
    nn = kw(ctx, "w_nilnil", D * 0.85)
    c = back(seg(t, nn - 0.1, nn + 0.3))
    if c > 0.01:
        pill(d, W / 2, 1060, "STILL 0 – 0", int(70 * min(1.1, c)), WHITE, NAVY, alpha=255 * min(1, c))
    # small rolling ball under the board
    if b > 0:
        bx = W / 2 + 330 * math.sin(t * 0.9)
        paste_ball(im, bx, 1240, 55 * b, rotm(0, t * 4 * math.cos(t * 0.9), 0))


def door(d, cx, cy, k, open_k, t):
    al = int(255 * min(1, k))
    if al <= 0:
        return
    w, h = 340, 560
    x0, y0 = cx - w / 2, cy - h / 2
    d.rectangle([x0 - 24, y0 - 24, x0 + w + 24, y0 + h], fill=(70, 52, 36, al))
    # dark room behind
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(15, 12, 10, al))
    # warm light from room
    d.polygon([(x0, y0 + h), (x0 + w, y0 + h), (x0 + w + 160 * open_k, y0 + h + 120), (x0 - 160 * open_k, y0 + h + 120)], fill=(255, 220, 140, int(90 * open_k * min(1, k))))
    # door leaf (perspective)
    ow = w * (1 - 0.75 * open_k)
    skew = 50 * open_k
    d.polygon([(x0, y0), (x0 + ow, y0 + skew), (x0 + ow, y0 + h - skew), (x0, y0 + h)], fill=(150, 104, 64, al), outline=(90, 62, 40, al))
    d.ellipse([x0 + ow - 40, cy - 12, x0 + ow - 16, cy + 12], fill=(230, 200, 120, al))
    # sign
    d.rounded_rectangle([cx - 230, y0 - 120, cx + 230, y0 - 40], radius=14, fill=(240, 240, 235, al))
    d.text((cx, y0 - 80), "DRESSING ROOM", font=font(44), fill=(30, 30, 40, al), anchor="mm")


def s4(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    so = kw(ctx, "w_so", D * 0.38)
    s = ease(seg(t, so - 0.2, so + 0.3))
    text(d, (W / 2, 330), "NO SHOOTOUTS", 96, alpha=255 * a * (1 - s))
    text(d, (W / 2, 450), "YET", 104, RED, alpha=255 * a * (1 - s))
    text(d, (W / 2, 330), "THE CAPTAINS", 96, alpha=255 * s)
    text(d, (W / 2, 450), "GO DOWNSTAIRS", 90, YELLOW, alpha=255 * s)
    if s < 1:
        # calendar style "1968" with crossed penalty spot
        k = back(seg(t, 0.2, 0.6)) * (1 - s)
        if k > 0.01:
            paste_ball(im, W / 2, 870, 150 * min(1, k), rotm(0.3, 0.4 + t * 0.5))
            d = BD(im)
            r = 190 * min(1, k)
            d.line([(W / 2 - r, 870 - r), (W / 2 + r, 870 + r)], fill=RED + (int(255 * min(1, k)),), width=26)
    if s > 0:
        dr = kw(ctx, "w_dressing", D * 0.6)
        ok = ease(seg(t, dr - 0.2, dr + 0.6))
        door(d, W / 2, 940, s, ok, t)
        rf = kw(ctx, "w_referee", D * 0.75)
        rb = back(seg(t, rf - 0.1, rf + 0.3))
        if rb > 0.01:
            pill(d, W / 2, 1300, "+ THE REFEREE", 54, (25, 25, 30), WHITE, alpha=255 * min(1, rb))


def s5(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    ca = kw(ctx, "w_italys", D * 0.4)
    s = ease(seg(t, ca - 0.2, ca + 0.3))
    text(d, (W / 2, 320), "70,000 FANS", 100, alpha=255 * a * (1 - s))
    text(d, (W / 2, 440), "WAITING...", 96, YELLOW, alpha=255 * a * (1 - s))
    ck = ease(seg(t, 0.1, 0.6)) * (1 - s * 0.6)
    crowd(im, 560, 1000, [(30, 100, 210), (240, 240, 240), (20, 140, 70), (200, 40, 40), (30, 100, 210)], t, 7, k=ck, jump=0.05)
    d = BD(im)
    # dots blinking "..."
    if s > 0:
        text(d, (W / 2, 320), "FACCHETTI", 100, alpha=255 * s)
        text(d, (W / 2, 440), "ITALY'S CAPTAIN", 76, ITA, alpha=255 * s)
        player(im, W / 2 - 220, 1180, 0.75, ITA, WHITE, "", t, alpha=int(255 * s))
        d = BD(im)
        d.rectangle([W / 2 - 220 - 128, 1180 - 0.75 * 220, W / 2 - 220 - 92, 1180 - 0.75 * 190], fill=YELLOW + (int(255 * s),))
    tl = kw(ctx, "w_tails", D * 0.85)
    b = back(seg(t, tl - 0.1, tl + 0.3))
    if b > 0.01:
        bx, by, bw, bh = W / 2 + 170, 820, 420 * min(1, b), 200 * min(1, b)
        d.rounded_rectangle([bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2], radius=60, fill=(255, 255, 255, 245))
        d.polygon([(bx - 150, by + bh / 2 - 8), (bx - 260, by + bh / 2 + 80), (bx - 70, by + bh / 2 - 8)], fill=(255, 255, 255, 245))
        if b > 0.5:
            d.text((bx, by + 4), "TAILS!", font=font(int(96 * min(1.1, b))), fill=NAVY + (255,), anchor="mm")


def s6(im, t, D, ctx):
    d = BD(im)
    # coin spinning, lands on TAILS
    land = 0.5
    if t < land:
        ph = t * 14
    else:
        ph = land * 14 + (math.ceil(land * 14 / (2 * math.pi)) * 2 * math.pi - land * 14) * ease(seg(t, land, land + 0.4))
    hop = 230 * math.sin(math.pi * clamp(t / land)) if t < land else 0
    coin(im, W / 2, 820 - hop, 220, ph, face="T")
    d = BD(im)
    a = ease(seg(t, 0.4, 0.8))
    text(d, (W / 2, 330), "TAILS", 120, COIN, alpha=255 * a)
    text(d, (W / 2, 450), "IT WAS!", 100, alpha=255 * a)
    it = kw(ctx, "w_italy", D * 0.7)
    b = back(seg(t, it - 0.1, it + 0.35))
    if b > 0.01:
        confetti(im, t - it, min(1, b))
        d = BD(im)
        pill(d, W / 2, 1180, "ITALY ARE THROUGH", int(64 * min(1.1, b)), ITA, WHITE, alpha=255 * min(1, b))
    cl = kw(ctx, "w_celebration", D * 0.45)
    c = ease(seg(t, cl - 0.1, cl + 0.3)) * (1 - (b if b > 0 else 0))
    if c > 0:
        text(d, (W / 2, 1180), "RUNS UPSTAIRS!", 64, YELLOW, alpha=255 * c)


def s7(im, t, D, ctx):
    d = BD(im)
    tw = kw(ctx, "w_two", D * 0.36)
    out = ease(seg(t, tw - 0.25, tw + 0.05))
    s = ease(seg(t, tw + 0.05, tw + 0.35))
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 320), "EUROPEAN", 100, alpha=255 * a * (1 - out))
    text(d, (W / 2, 440), "CHAMPIONS 1968", 90, ITA, alpha=255 * a * (1 - out))
    tk = back(seg(t, 0.2, 0.7)) * (1 - out)
    trophy(im, W / 2, 900, GOLD, tk, t)
    if s > 0:
        d = BD(im)
        pill(d, W / 2, 330, "1970", 96, YELLOW, alpha=255 * s)
        text(d, (W / 2, 460), "PENALTY SHOOTOUT", 80, alpha=255 * s)
        ap = kw(ctx, "w_approved", D * 0.64)
        g = ease(seg(t, tw + 0.1, tw + 0.5))
        x0, y0, gw, gh = goal_frame(BD(im), W / 2, 870) if g > 0.5 else (0, 0, 0, 0)
        # ball flying into the goal
        kb = ease(seg(t, ap - 0.2, ap + 0.6))
        bx = W / 2 + 200 * kb
        by = 1250 - 430 * kb
        paste_ball(im, bx, by, 60 - 20 * kb, rotm(t * 6, t * 4), shadow=False)
        d = BD(im)
        sp = ease(seg(t, tw + 0.1, tw + 0.4))
        d.ellipse([W / 2 - 14, 1300 - 6, W / 2 + 14, 1300 + 6], fill=(255, 255, 255, int(255 * sp)))
        ck = back(seg(t, ap + 0.3, ap + 0.7))
        checkmark(d, W / 2 + 330, 1220, 60, ck)


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.63)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "HEADS", 104, alpha=255 * a)
    text(d, (W / 2, 450), "OR TAILS?", 104, COIN, alpha=255 * a)
    hop = abs(math.sin(t * 2.6)) * 120
    coin(im, W / 2, 850 - hop, 150, t * 8)
    d = BD(im)
    f_t = kw(ctx, "w_follow", D * 0.37)
    fa = back(seg(t, f_t - 0.1, f_t + 0.3)) * (1 - e)
    if fa > 0.01:
        p = 1 + 0.05 * math.sin(t * 8)
        cx, cy = W / 2, 1150
        bw, bh = 320 * fa * p, 115 * fa * p
        d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=bh / 2, fill=RED + (255,))
        if fa > 0.5:
            d.text((cx, cy + 4), "FOLLOW", font=font(int(56 * fa * p)), fill=WHITE, anchor="mm")
    if e > 0:
        text(d, (W / 2, 330 + (1 - e) * 40), "NOW YOU", 104, WHITE, alpha=255 * e)
        text(d, (W / 2, 445 + (1 - e) * 40), "KNOW WHY", 110, YELLOW, alpha=255 * e)
        pill(d, W / 2, 1150, "@footywhy", 60, (255, 255, 255), (10, 20, 40), alpha=255 * e)


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8]
KEYWORDS = {1: {"really": "w_really"}, 2: {"penalty": "w_penalty", "second": "w_second", "just": "w_just"},
            3: {"june": "w_june", "italy": "w_italy", "after": "w_after", "minutes": "w_minutes", "nilnil": "w_nilnil"},
            4: {"so": "w_so", "dressing": "w_dressing", "referee": "w_referee"},
            5: {"italys": "w_italys", "tails": "w_tails"},
            6: {"celebration": "w_celebration", "italy": "w_italy"},
            7: {"two": "w_two", "approved": "w_approved"},
            8: {"follow": "w_follow", "now": "w_now"}}
