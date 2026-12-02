"""Why was the World Cup trophy once found by a dog? (Pickles, 1966)"""
import math
from core import *
from lib import *
from PIL import Image, ImageDraw

DOG_B = (30, 30, 36)
DOG_W = (245, 245, 240)
PAPER = (225, 220, 205)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def dog(im, cx, cy, s, t, walk=0.0, sniff=0.0, wag=1.0, alpha=1.0, flip=False):
    """black-and-white collie, cy = ground line, faces right (or left if flip)"""
    if s < 0.03 or alpha <= 0.01:
        return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    f = -1 if flip else 1
    X = lambda x: cx + f * x * s
    Y = lambda y: cy + y * s
    bob = math.sin(t * 10) * 4 * walk
    # legs
    for i, lx in enumerate((-95, -60, 60, 95)):
        sw = math.sin(t * 10 + i * math.pi / 2 + (math.pi if i % 2 else 0)) * 22 * walk
        d.line([(X(lx), Y(-70 + bob)), (X(lx + sw), Y(0))], fill=DOG_B + (255,), width=int(26 * s))
        d.ellipse([X(lx + sw) - 16 * s, Y(-10), X(lx + sw) + 16 * s, Y(6)], fill=DOG_W + (255,))
    # tail
    ta = math.sin(t * 12) * 0.6 * wag
    tx, ty = X(-125), Y(-125 + bob)
    d.line([(tx, ty), (tx - f * 80 * s * math.cos(ta + 0.6), ty - 80 * s * math.sin(ta + 0.6))], fill=DOG_B + (255,), width=int(28 * s))
    d.ellipse([tx - f * 80 * s * math.cos(ta + 0.6) - 16 * s, ty - 80 * s * math.sin(ta + 0.6) - 16 * s, tx - f * 80 * s * math.cos(ta + 0.6) + 16 * s, ty - 80 * s * math.sin(ta + 0.6) + 16 * s], fill=DOG_W + (255,))
    # body
    d.ellipse([X(-140) if f > 0 else X(140), Y(-170 + bob), X(140) if f > 0 else X(-140), Y(-60 + bob)], fill=DOG_B + (255,))
    # white chest/belly
    d.ellipse([X(40) if f > 0 else X(140), Y(-150 + bob), X(140) if f > 0 else X(40), Y(-60 + bob)], fill=DOG_W + (255,))
    # head (lowered when sniffing)
    hy = -205 + 90 * sniff + bob
    hx = 150 + 25 * sniff
    d.ellipse([X(hx - 60) if f > 0 else X(hx + 60), Y(hy - 55), X(hx + 60) if f > 0 else X(hx - 60), Y(hy + 55)], fill=DOG_B + (255,))
    # snout (white)
    sx0, sx1 = hx + 20, hx + 105
    d.ellipse([X(sx0) if f > 0 else X(sx1), Y(hy - 5), X(sx1) if f > 0 else X(sx0), Y(hy + 45)], fill=DOG_W + (255,))
    d.ellipse([X(sx1 - 22) - 0, Y(hy + 2), X(sx1 - 2), Y(hy + 22)] if f > 0 else [X(sx1 - 2), Y(hy + 2), X(sx1 - 22), Y(hy + 22)], fill=(15, 15, 15, 255))
    # white blaze
    d.polygon([(X(hx - 5), Y(hy - 55)), (X(hx + 15), Y(hy - 55)), (X(hx + 30), Y(hy + 5)), (X(hx + 10), Y(hy + 5))], fill=DOG_W + (255,))
    # eye
    d.ellipse([X(hx + 22) - 9 * s, Y(hy - 22) - 9 * s, X(hx + 22) + 9 * s, Y(hy - 22) + 9 * s], fill=(255, 255, 255, 255))
    d.ellipse([X(hx + 24) - 5 * s, Y(hy - 21) - 5 * s, X(hx + 24) + 5 * s, Y(hy - 21) + 5 * s], fill=(10, 10, 10, 255))
    # ear
    d.polygon([(X(hx - 40), Y(hy - 40)), (X(hx - 10), Y(hy - 105)), (X(hx + 5), Y(hy - 45))], fill=DOG_B + (255,))
    if alpha < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(L)


def case(d, cx, cy, a):
    al = int(255 * a)
    if al <= 0:
        return
    d.rectangle([cx - 230, cy + 160, cx + 230, cy + 300], fill=(90, 60, 40, al))
    d.rectangle([cx - 230, cy + 160, cx + 230, cy + 175], fill=(140, 100, 70, al))
    d.rectangle([cx - 210, cy - 300, cx + 210, cy + 160], fill=(200, 230, 255, int(35 * a)), outline=(220, 240, 255, int(200 * a)), width=6)
    d.line([(cx - 170, cy - 260), (cx - 100, cy - 190)], fill=(255, 255, 255, int(120 * a)), width=6)


def package(d, cx, cy, s, open_k, al):
    w, h = 220 * s, 150 * s
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=10, fill=PAPER + (int(al * (1 - open_k)),))
    if open_k < 1:
        a2 = int(al * (1 - open_k))
        for i in range(5):
            y = cy - h / 2 + 18 * s + i * 24 * s
            d.line([(cx - w / 2 + 14 * s, y), (cx + w / 2 - 14 * s - (i % 2) * 40 * s, y)], fill=(130, 125, 115, a2), width=max(2, int(5 * s)))
        d.line([(cx, cy - h / 2), (cx, cy + h / 2)], fill=(150, 110, 60, a2), width=max(2, int(8 * s)))
        d.line([(cx - w / 2, cy), (cx + w / 2, cy)], fill=(150, 110, 60, a2), width=max(2, int(8 * s)))


def car(d, cx, cy, al):
    d.rounded_rectangle([cx - 260, cy - 120, cx + 260, cy], radius=40, fill=(70, 110, 160, al))
    d.polygon([(cx - 150, cy - 120), (cx - 90, cy - 210), (cx + 110, cy - 210), (cx + 170, cy - 120)], fill=(60, 95, 140, al))
    d.polygon([(cx - 120, cy - 125), (cx - 75, cy - 190), (cx + 5, cy - 190), (cx + 5, cy - 125)], fill=(180, 215, 240, al))
    d.polygon([(cx + 20, cy - 125), (cx + 20, cy - 190), (cx + 100, cy - 190), (cx + 145, cy - 125)], fill=(180, 215, 240, al))
    for wx in (cx - 160, cx + 160):
        d.ellipse([wx - 60, cy - 60, wx + 60, cy + 60], fill=(25, 25, 30, al))
        d.ellipse([wx - 25, cy - 25, wx + 25, cy + 25], fill=(170, 170, 180, al))


def s1(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 310 - (1 - a) * 50), "FOUND", 104, alpha=255 * a)
    text(d, (W / 2, 430 - (1 - a) * 50), "BY A DOG?", 110, YELLOW, alpha=255 * a)
    tk = back(seg(t, 0.2, 0.7))
    trophy(im, W / 2 + 230, 900, GOLD, tk, t)
    dk = ease(seg(t, 0.4, 1.0))
    dog(im, W / 2 - 520 + 300 * dk, 1180, 1.0, t, walk=1 - dk * 0.8, sniff=0.5 + 0.5 * math.sin(t * 3) * dk, alpha=dk)
    d = BD(im)
    st = kw(ctx, "w_stolen", D * 0.65)
    b = back(seg(t, st - 0.1, st + 0.3))
    if b > 0.01:
        pill(d, W / 2, 1290, "BUT FIRST: IT WAS STOLEN", int(52 * min(1.1, b)), RED, WHITE, alpha=255 * min(1, b))


def s2(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    pill(d, W / 2, 320, "MARCH 1966", 84, YELLOW, alpha=255 * a)
    fm = kw(ctx, "w_four", 1.6)
    b = ease(seg(t, fm - 0.1, fm + 0.3))
    text(d, (W / 2, 450), "4 MONTHS BEFORE THE WORLD CUP", 52, alpha=255 * b)
    sh = kw(ctx, "w_show", D * 0.75)
    c = ease(seg(t, kw(ctx, "w_trophy", D * 0.65) - 0.2, kw(ctx, "w_trophy", D * 0.65) + 0.3))
    case(d, W / 2, 930, c)
    trophy(im, W / 2, 960, GOLD, back(seg(t, kw(ctx, "w_trophy", D * 0.65) - 0.1, kw(ctx, "w_trophy", D * 0.65) + 0.4)), t)
    d = BD(im)
    lb = ease(seg(t, sh - 0.1, sh + 0.3))
    pill(d, W / 2, 1290, "STAMP EXHIBITION · LONDON", 50, WHITE, NAVY, alpha=255 * lb)
    if c < 0.5:
        # calendar before the case appears
        ca = ease(seg(t, 0.3, 0.7)) * (1 - ease(seg(t, kw(ctx, "w_trophy", D * 0.65) - 0.4, kw(ctx, "w_trophy", D * 0.65))))
        if ca > 0.01:
            al = int(255 * ca)
            d.rounded_rectangle([W / 2 - 200, 650, W / 2 + 200, 1050], radius=30, fill=(245, 245, 245, al))
            d.rounded_rectangle([W / 2 - 200, 650, W / 2 + 200, 760], radius=30, fill=(220, 50, 50, al))
            d.rectangle([W / 2 - 200, 730, W / 2 + 200, 760], fill=(220, 50, 50, al))
            d.text((W / 2, 705), "MARCH", font=font(56), fill=(255, 255, 255, al), anchor="mm")
            d.text((W / 2, 900), "1966", font=font(120), fill=(30, 30, 40, al), anchor="mm")


def s3(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.4))
    text(d, (W / 2, 330), "VANISHED!", 110, RED, alpha=255 * a)
    case(d, W / 2, 930, 1.0)
    va = kw(ctx, "w_vanished", 0.35)
    gone = ease(seg(t, va, va + 0.5))
    trophy(im, W / 2, 960, GOLD, 1 - gone, t)
    d = BD(im)
    text(d, (W / 2, 900), "?", max(4, int(200 * gone)), YELLOW, alpha=255 * gone)
    rn = kw(ctx, "w_ransom", 1.4)
    k = back(seg(t, rn - 0.1, rn + 0.4))
    if k > 0.01:
        L = Image.new("RGBA", (560, 420), (0, 0, 0, 0))
        dd = ImageDraw.Draw(L)
        dd.rectangle([20, 20, 540, 400], fill=(250, 246, 232, 255), outline=(180, 170, 150, 255), width=4)
        dd.text((280, 90), "RANSOM", font=font(64), fill=(160, 20, 20, 255), anchor="mm")
        for i in range(3):
            dd.line([(70, 160 + i * 36), (490 - i * 60, 160 + i * 36)], fill=(120, 120, 130, 255), width=6)
        ff = kw(ctx, "w_fifteen", 2.5)
        if t > ff - 0.1:
            dd.text((280, 330), "£15,000", font=font(92), fill=(20, 20, 30, 255), anchor="mm")
        L = L.rotate(-6 + 2 * math.sin(t * 2), resample=Image.BICUBIC, expand=True)
        sc = min(1.1, k)
        L = L.resize((max(1, int(L.width * sc)), max(1, int(L.height * sc))))
        im.alpha_composite(L, (int(W / 2 + 120 - L.width / 2), int(1050 - L.height / 2)))


def s4(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330), "A WEEK LATER", 100, alpha=255 * a)
    # street
    d.rectangle([0, 1180, W, 1200], fill=(120, 130, 150, 255))
    for i in range(6):
        x = (i * 220 - t * 120) % (W + 220) - 110
        d.rectangle([x, 1215, x + 110, 1225], fill=(90, 100, 120, 255))
    # man (simple figure) and dog walking
    dc = kw(ctx, "w_david", 0.8)
    m = ease(seg(t, 0.1, 0.6))
    player(im, W / 2 - 230, 990, 0.8, (110, 90, 70), (110, 90, 70), "", t * 2, alpha=int(255 * m))
    d = BD(im)
    if m > 0:
        d.line([(W / 2 - 230 + 110, 920), (W / 2 + 120, 1000)], fill=(200, 60, 60, int(255 * m)), width=6)
        pill(d, W / 2 - 230, 600, "DAVID CORBETT", 44, WHITE, NAVY, alpha=255 * m)
    pk = kw(ctx, "w_pickles", D * 0.53)
    p = ease(seg(t, 0.1, 0.6))
    dog(im, W / 2 + 160, 1180, 0.95, t, walk=1.0, alpha=max(p, 0.001))
    d = BD(im)
    pb = back(seg(t, pk - 0.05, pk + 0.3))
    if pb > 0.01:
        pill(d, W / 2 + 200, 800, "PICKLES", int(66 * min(1.1, pb)), YELLOW, alpha=255 * min(1, pb))
        text(d, (W / 2 + 200, 880), "the collie", 44, (220, 225, 235), alpha=255 * min(1, pb))


def s5(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    wr = kw(ctx, "w_wrapped", D * 0.46)
    wc = kw(ctx, "w_world", D * 0.72)
    s = ease(seg(t, wc - 0.2, wc + 0.3))
    text(d, (W / 2, 330), "SNIFF...", 104, alpha=255 * a * (1 - s))
    text(d, (W / 2, 330), "THE WORLD CUP!", 96, YELLOW, alpha=255 * s)
    d.rectangle([0, 1180, W, 1200], fill=(120, 130, 150, 255))
    car(d, W / 2 + 230, 1150, 255)
    # bushes
    pkx, pky = W / 2 - 60, 1130
    pa = ease(seg(t, kw(ctx, "w_package", 1.1) - 0.2, kw(ctx, "w_package", 1.1) + 0.2))
    package(d, pkx, pky, 0.75, s, int(255 * pa))
    sn = 0.5 + 0.5 * math.sin(t * 8)
    dog(im, W / 2 - 380, 1180, 0.85, t, walk=0.15, sniff=1.0 if t > 0.5 else t * 2, wag=1.5)
    d = BD(im)
    # sniff lines
    for i in range(3):
        ph = (t * 2 + i / 3) % 1
        x = W / 2 - 170 + ph * 60
        d.arc([x - 20, 1060 - i * 18, x + 20, 1100 - i * 18], 300, 60, fill=(255, 255, 255, int(200 * (1 - ph) * (1 - s))), width=5)
    nb = ease(seg(t, wr - 0.1, wr + 0.3)) * (1 - s)
    if nb > 0:
        pill(d, pkx, 960, "WRAPPED IN NEWSPAPER", 44, WHITE, NAVY, alpha=255 * nb)
    if s > 0:
        # glow + trophy rising out of package
        for g in range(4):
            r = 120 + g * 50
            d.ellipse([pkx - r, pky - 200 - r, pkx + r, pky - 200 + r], fill=(255, 220, 120, int(30 * s)))
        trophy(im, pkx, pky - 160 * s, GOLD, 0.8 * s, t)


def s6(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330), "HERO DOG", 110, YELLOW, alpha=255 * a)
    dog(im, W / 2 - 60, 1250, 1.05, t, wag=2.0)
    d = BD(im)
    md = kw(ctx, "w_medal", 0.7)
    mk = back(seg(t, md - 0.1, md + 0.3))
    if mk > 0.01:
        cx, cy = W / 2 + 120, 1065
        d.polygon([(cx - 30, cy - 90), (cx + 30, cy - 90), (cx + 12, cy - 30), (cx - 12, cy - 30)], fill=(200, 40, 50, 255))
        r = 42 * min(1.1, mk)
        d.ellipse([cx - r, cy - 30 - r * 0.2, cx + r, cy - 30 + r * 1.8], fill=GOLD + (255,), outline=(255, 235, 160, 255), width=4)
        pill(d, W / 2, 560, "A MEDAL", 50, GOLD, alpha=255 * min(1, mk))
    df = kw(ctx, "w_dog", 2.0)
    fk = back(seg(t, df - 0.1, df + 0.3))
    if fk > 0.01:
        cx, cy = W / 2 + 330, 1180
        sc = min(1.1, fk)
        d.chord([cx - 110 * sc, cy - 70 * sc, cx + 110 * sc, cy + 70 * sc], 0, 180, fill=(220, 60, 60, 255))
        d.ellipse([cx - 110 * sc, cy - 20 * sc, cx + 110 * sc, cy + 20 * sc], fill=(170, 110, 60, 255))
        pill(d, W / 2, 650, "1 YEAR OF DOG FOOD", 50, WHITE, NAVY, alpha=255 * min(1, fk))
    vp = kw(ctx, "w_victory", D * 0.74)
    vk = back(seg(t, vp - 0.15, vp + 0.3))
    if vk > 0.01:
        confetti(im, t - vp, min(1, vk))
        d = BD(im)
        pill(d, W / 2, 740, "ENGLAND'S VICTORY PARTY", 52, RED, WHITE, alpha=255 * min(1, vk))


def s7(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.4))
    pill(d, W / 2, 320, "THE TWIST", 84, RED, WHITE, alpha=255 * a)
    yr = kw(ctx, "w_1983", 1.15)
    b = ease(seg(t, yr - 0.1, yr + 0.3))
    text(d, (W / 2, 450), "1983 · BRAZIL", 84, GREEN, alpha=255 * b)
    st = kw(ctx, "w_stolen", D * 0.38)
    gone = ease(seg(t, st, st + 0.6))
    trophy(im, W / 2, 960, GOLD, back(seg(t, 0.2, 0.6)) * (1 - gone), t)
    d = BD(im)
    if gone > 0:
        text(d, (W / 2, 880), "?", max(4, int(220 * gone)), YELLOW, alpha=255 * gone)
    nd = kw(ctx, "w_no", D * 0.59)
    nk = ease(seg(t, nd - 0.1, nd + 0.3))
    if nk > 0:
        dog(im, W / 2 + 280, 1240, 0.6, t, sniff=0.5 + 0.5 * math.sin(t * 4), alpha=nk * 0.9, wag=0.2)
        d = BD(im)
    ms = kw(ctx, "w_missing", D * 0.87)
    mk = back(seg(t, ms - 0.15, ms + 0.3))
    if mk > 0.01:
        L = Image.new("RGBA", (700, 200), (0, 0, 0, 0))
        dd = ImageDraw.Draw(L)
        dd.rounded_rectangle([10, 10, 690, 190], radius=20, outline=RED + (255,), width=12)
        dd.text((350, 102), "STILL MISSING", font=font(84), fill=RED + (255,), anchor="mm")
        L = L.rotate(8, resample=Image.BICUBIC, expand=True)
        sc = 1.4 - 0.4 * min(1, mk)
        L = L.resize((int(L.width * sc), int(L.height * sc)))
        im.alpha_composite(L, (int(W / 2 - L.width / 2), int(1150 - L.height / 2)))


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.75)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "THE REAL HERO", 96, alpha=255 * a)
    text(d, (W / 2, 450), "OF 1966?", 104, YELLOW, alpha=255 * a)
    dog(im, W / 2 - 20, 1080, 1.0, t, wag=2.0)
    d = BD(im)
    f_t = kw(ctx, "w_follow", D * 0.61)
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
KEYWORDS = {1: {"stolen": "w_stolen"}, 2: {"four": "w_four", "trophy": "w_trophy", "show": "w_show"},
            3: {"vanished": "w_vanished", "ransom": "w_ransom", "fifteen": "w_fifteen"},
            4: {"david": "w_david", "pickles": "w_pickles"},
            5: {"package": "w_package", "wrapped": "w_wrapped", "world": "w_world"},
            6: {"medal": "w_medal", "dog": "w_dog", "victory": "w_victory"},
            7: {"1983": "w_1983", "stolen": "w_stolen", "no": "w_no", "missing": "w_missing"},
            8: {"follow": "w_follow", "now": "w_now"}}
