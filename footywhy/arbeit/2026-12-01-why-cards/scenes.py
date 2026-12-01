"""Why do referees show yellow and red cards? (Ken Aston, traffic light, 1966 -> 1970)"""
import math
from core import *
from lib import *
from PIL import Image, ImageDraw

CARD_Y = (255, 205, 40)
CARD_R = (235, 45, 45)
ENG = (245, 245, 245)
ARG = (120, 190, 240)
BLUE = (70, 140, 255)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def card(im, cx, cy, h, col, ang=0.0, flip=1.0, alpha=1.0):
    """referee card, flip = horizontal scale (cos of 3D turn), ang in degrees"""
    if h < 4 or alpha <= 0.01:
        return
    w = h * 0.68
    L = Image.new("RGBA", (int(h * 1.6), int(h * 1.6)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    c = L.width / 2
    fw = max(2, w * abs(flip))
    shade = 0.75 + 0.25 * abs(flip)
    fc = tuple(int(v * shade) for v in col)
    d.rounded_rectangle([c - fw / 2 + h * 0.04, c - h / 2 + h * 0.05, c + fw / 2 + h * 0.04, c + h / 2 + h * 0.05], radius=h * 0.06, fill=(0, 0, 0, 90))
    d.rounded_rectangle([c - fw / 2, c - h / 2, c + fw / 2, c + h / 2], radius=h * 0.06, fill=fc + (255,))
    d.polygon([(c - fw / 2 + 4, c - h / 2 + 4), (c - fw / 2 + fw * 0.45, c - h / 2 + 4), (c - fw / 2 + 4, c - h / 2 + h * 0.35)], fill=(255, 255, 255, 50))
    L = L.rotate(ang, resample=Image.BICUBIC)
    if alpha < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))


def traffic_light(d, cx, cy, s, state, alpha=255, pole=True):
    """state: dict of lamp -> brightness 0..1 for 'r','y','g'"""
    al = int(alpha)
    if al <= 0:
        return
    bw, bh = 150 * s, 400 * s
    if pole:
        d.rectangle([cx - 14 * s, cy + bh / 2, cx + 14 * s, cy + bh / 2 + 380 * s], fill=(60, 66, 80, al))
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=30 * s, fill=(28, 30, 38, al), outline=(90, 96, 110, al), width=max(2, int(5 * s)))
    for i, (k, on_col) in enumerate([("r", (255, 60, 50)), ("y", (255, 200, 40)), ("g", (60, 220, 110))]):
        ly = cy - bh / 2 + bh * (0.18 + i * 0.32)
        b = state.get(k, 0)
        off = tuple(int(c * 0.22) for c in on_col)
        col = tuple(int(off[j] + (on_col[j] - off[j]) * b) for j in range(3))
        r = 52 * s
        if b > 0.05:
            for g in range(3):
                rr = r * (1.25 + g * 0.3)
                d.ellipse([cx - rr, ly - rr, cx + rr, ly + rr], fill=on_col + (int(al * 0.13 * b),))
        d.ellipse([cx - r, ly - r, cx + r, ly + r], fill=col + (al,))


def bubble(d, cx, cy, w, h, s, txt, size, fg=NAVY, tail=-1, alpha=255):
    if s <= 0.01:
        return
    al = int(alpha * min(1, s))
    w, h = w * min(1, s), h * min(1, s)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h * 0.35, fill=(255, 255, 255, al))
    tx = cx + tail * w * 0.25
    d.polygon([(tx - 25, cy + h / 2 - 5), (tx + tail * 60, cy + h / 2 + 60), (tx + 25, cy + h / 2 - 5)], fill=(255, 255, 255, al))
    if s > 0.5:
        d.text((cx, cy + 2), txt, font=font(size), fill=fg + (al,), anchor="mm")


def referee(im, cx, cy, sc, t, alpha=255):
    player(im, cx, cy, sc, (25, 25, 30), (25, 25, 30), "", t, alpha=int(alpha))


def s1(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 310 - (1 - a) * 50), "WHY YELLOW", 100, CARD_Y, alpha=255 * a)
    text(d, (W / 2, 430 - (1 - a) * 50), "& RED CARDS?", 100, CARD_R, alpha=255 * a)
    k1 = back(seg(t, 0.2, 0.7))
    k2 = back(seg(t, 0.4, 0.9))
    card(im, W / 2 - 140, 860 + math.sin(t * 2.3) * 14, 360 * k1, CARD_Y, -12 + 5 * math.sin(t * 1.7), (0.75 + 0.25 * math.cos(t * 1.6)))
    card(im, W / 2 + 140, 880 + math.sin(t * 2.0 + 1) * 14, 360 * k2, CARD_R, 12 + 5 * math.sin(t * 1.4), (0.75 + 0.25 * math.cos(t * 1.6 + 1.3)))
    tr = kw(ctx, "w_traffic", D * 0.7)
    b = ease(seg(t, tr - 0.1, tr + 0.35))
    if b > 0:
        d = BD(im)
        pill(d, W / 2, 1250 + (1 - b) * 30, "IDEA: A TRAFFIC LIGHT", 54, WHITE, NAVY, alpha=255 * b)


def s2(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.4))
    pill(d, W / 2, 340, "BEFORE 1970", 84, YELLOW, alpha=255 * a)
    pa = ease(seg(t, 0.2, 0.6))
    referee(im, W / 2 - 160, 1080, 0.95, t, alpha=255 * pa)
    d = BD(im)
    nc = kw(ctx, "w_no", D * 0.5)
    b = back(seg(t, nc - 0.1, nc + 0.3))
    # empty dashed card outline + cross
    if b > 0.01:
        cx, cy, h = W / 2 + 230, 820, 300 * min(1.1, b)
        w = h * 0.68
        al = int(255 * min(1, b))
        for i in range(12):
            f0, f1 = i / 12, (i + 0.55) / 12
            per = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2), (cx - w / 2, cy - h / 2)]
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=16, outline=(200, 210, 230, al), width=8)
        d.line([(cx - w * 0.7, cy - h * 0.55), (cx + w * 0.7, cy + h * 0.55)], fill=CARD_R + (al,), width=24)
        text(d, (cx, cy + h / 2 + 70), "NO CARDS", 64, WHITE, alpha=al)


def flag_bar(d, x0, y0, w, h, cols, al):
    n = len(cols)
    for i, c in enumerate(cols):
        d.rectangle([x0, y0 + i * h / n, x0 + w, y0 + (i + 1) * h / n], fill=c + (al,))


def s3(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    pill(d, W / 2, 320, "WORLD CUP 1966", 76, YELLOW, alpha=255 * a)
    en = kw(ctx, "w_england", 2.9)
    b = ease(seg(t, en - 0.2, en + 0.3))
    if b > 0:
        al = int(255 * b)
        d.rounded_rectangle([90, 410, W - 90, 520], radius=30, fill=(10, 14, 24, int(230 * b)), outline=(80, 90, 110, al), width=4)
        d.text((310, 467), "ENGLAND", font=font(54), fill=WHITE + (al,), anchor="mm")
        d.text((W / 2, 467), "vs", font=font(48), fill=YELLOW + (al,), anchor="mm")
        d.text((W - 310, 467), "ARGENTINA", font=font(54), fill=ARG + (al,), anchor="mm")
    # spinning ball until the match-up appears
    ba = back(seg(t, 0.1, 0.6)) * (1 - ease(seg(t, en + 0.1, en + 0.6)))
    if ba > 0.01:
        paste_ball(im, W / 2, 880 + math.sin(t * 2.2) * 14, 250 * ba, rotm(0.4 + t * 1.3, t * 1.8, 0.3))
        d = BD(im)
        text(d, (W / 2, 1220), "ENGLAND HOSTS", 64, WHITE, alpha=255 * min(1, ba) * ease(seg(t, 0.6, 1.0)))
    so = kw(ctx, "w_german", D * 0.5)
    pa = ease(seg(t, en + 0.2, en + 0.7))
    referee(im, W / 2 - 220, 1120, 0.9, t, alpha=255 * pa)
    player(im, W / 2 + 220, 1120, 0.9, ARG, (20, 30, 60), "", t + 1, alpha=int(255 * pa))
    d = BD(im)
    # captain armband
    if pa > 0:
        d.rectangle([W / 2 + 220 - 150, 1120 - 0.9 * 220, W / 2 + 220 - 105, 1120 - 0.9 * 190], fill=YELLOW + (int(255 * pa),))
    se = kw(ctx, "w_sent", D * 0.6)
    pk = ease(seg(t, se - 0.1, se + 0.3))
    if pk > 0:
        d.line([(W / 2 - 100, 1010), (W / 2 + 60, 760 - 0 * pk)], fill=(0, 0, 0, 0))
        pill(d, W / 2 + 220, 700, "SENT OFF", 48, CARD_R, WHITE, alpha=255 * pk)
    sp = kw(ctx, "w_spoke", D * 0.8)
    q = back(seg(t, sp - 0.1, sp + 0.3))
    bubble(d, W / 2 - 200, 640, 440, 130, q, "NO SPANISH", 56, tail=-1)


def stopwatch(d, cx, cy, r, t, al):
    d.rectangle([cx - 22, cy - r - 40, cx + 22, cy - r - 8], fill=(200, 205, 215, al))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 245, 250, al), outline=(40, 50, 70, al), width=12)
    for i in range(12):
        an = i / 12 * 2 * math.pi
        d.line([(cx + r * 0.78 * math.sin(an), cy - r * 0.78 * math.cos(an)), (cx + r * 0.9 * math.sin(an), cy - r * 0.9 * math.cos(an))], fill=(40, 50, 70, al), width=6)
    an = t * 2.4
    d.line([(cx, cy), (cx + r * 0.7 * math.sin(an), cy - r * 0.7 * math.cos(an))], fill=CARD_R + (al,), width=10)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(40, 50, 70, al))


def s4(im, t, D, ctx):
    d = BD(im)
    sw = kw(ctx, "w_even", D * 0.47)
    s = ease(seg(t, sw - 0.2, sw + 0.3))
    a = ease(seg(t, 0.05, 0.45))
    # part 1: arguing, clock running
    text(d, (W / 2, 330), "ARGUING", 100, alpha=255 * a * (1 - s))
    text(d, (W / 2, 450), "FOR MINUTES", 96, YELLOW, alpha=255 * a * (1 - s))
    if s < 1:
        k = back(seg(t, 0.2, 0.6)) * (1 - s)
        stopwatch(d, W / 2, 870, 230 * min(1, k), t, int(255 * min(1, k)))
        rf = kw(ctx, "w_refused", 2.2)
        b = back(seg(t, rf - 0.1, rf + 0.3)) * (1 - s)
        if b > 0.01:
            pill(d, W / 2, 1230, "REFUSED TO LEAVE", 58, CARD_R, WHITE, alpha=255 * min(1, b))
    # part 2: Charlton brothers unsure
    if s > 0:
        text(d, (W / 2, 330), "BOOKED", 104, alpha=255 * s)
        text(d, (W / 2, 450), "OR NOT?", 104, YELLOW, alpha=255 * s)
        for i, x in enumerate((W / 2 - 200, W / 2 + 200)):
            player(im, x, 1030, 0.85, ENG, (200, 30, 40), "", t + i, alpha=int(255 * s))
        d = BD(im)
        for i, x in enumerate((W / 2 - 200, W / 2 + 200)):
            qa = ease(seg(t, sw + 0.4 + i * 0.25, sw + 0.8 + i * 0.25))
            text(d, (x, 580 + math.sin(t * 4 + i) * 14), "?", 130, YELLOW, alpha=255 * qa)
        ch = kw(ctx, "w_charlton", sw + 0.8)
        ca = ease(seg(t, ch - 0.1, ch + 0.3))
        pill(d, W / 2, 1295, "THE CHARLTON BROTHERS", 50, WHITE, NAVY, alpha=255 * ca)


def s5(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 320), "KEN ASTON", 104, alpha=255 * a)
    text(d, (W / 2, 430), "REFEREE CHIEF", 72, YELLOW, alpha=255 * a)
    # road with moving dashes
    ra = ease(seg(t, 0.2, 0.6))
    d.polygon([(W / 2 - 120, 900), (W / 2 + 120, 900), (W / 2 + 470, 1330), (W / 2 - 470, 1330)], fill=(40, 44, 56, int(255 * ra)))
    for i in range(6):
        ph = ((t * 0.9 + i / 6) % 1)
        y0 = 900 + ph ** 1.6 * 430
        hh = 10 + ph * 50; ww = 4 + ph * 14
        d.rectangle([W / 2 - ww, y0, W / 2 + ww, min(1330, y0 + hh)], fill=(240, 240, 240, int(220 * ra)))
    tl = kw(ctx, "w_traffic", D * 0.5)
    la = back(seg(t, tl - 0.15, tl + 0.3))
    if la > 0.01:
        # yellow -> red as in Aston's story
        ry = ease(seg(t, tl + 0.4, tl + 1.0))
        st = {"y": 1 - ry, "r": ry}
        traffic_light(d, W / 2 + 330, 800, 0.85 * min(1, la), st, alpha=255 * min(1, la))
    ke = kw(ctx, "w_kensington", D * 0.62)
    kb = ease(seg(t, ke - 0.1, ke + 0.3))
    if kb > 0:
        d.rounded_rectangle([80, 640, 560, 800], radius=14, fill=(250, 250, 250, int(255 * kb)), outline=(30, 30, 30, int(255 * kb)), width=6)
        d.text((320, 690), "KENSINGTON", font=font(52), fill=(30, 30, 30, int(255 * kb)), anchor="mm")
        d.text((320, 755), "HIGH STREET", font=font(46), fill=(200, 40, 40, int(255 * kb)), anchor="mm")
    cl = kw(ctx, "w_clicked", D * 0.8)
    cb = back(seg(t, cl - 0.1, cl + 0.3))
    if cb > 0.01:
        r = 70 * min(1.1, cb)
        d.ellipse([W / 2 - 330 - r, 1010 - r, W / 2 - 330 + r, 1010 + r], fill=YELLOW + (int(255 * min(1, cb)),))
        text(d, (W / 2 - 330, 1012), "!", int(110 * min(1.1, cb)), NAVY, stroke=0, alpha=255 * min(1, cb))


def s6(im, t, D, ctx):
    d = BD(im)
    rd = kw(ctx, "w_red", D * 0.42)
    off = kw(ctx, "w_off", D * 0.7)
    yb = ease(seg(t, 0.0, 0.35))
    rb = ease(seg(t, rd - 0.15, rd + 0.25))
    st = {"y": yb * (1 - rb), "r": rb}
    traffic_light(d, 210, 760, 0.75, st, alpha=255 * ease(seg(t, 0, 0.3)), pole=False)
    # right side: cards with captions
    yk = back(seg(t, 0.1, 0.5))
    card(im, W / 2 + 60, 800, 300 * yk, CARD_Y, -8 + 4 * math.sin(t * 2), 1.0, alpha=1 - 0.65 * rb)
    rk = back(seg(t, rd - 0.1, rd + 0.3))
    card(im, W / 2 + 260, 840, 330 * rk, CARD_R, 10 + 4 * math.sin(t * 2.2), 1.0)
    d = BD(im)
    text(d, (W / 2, 330), "YELLOW =", 88, CARD_Y, alpha=255 * yb * (1 - rb))
    text(d, (W / 2, 440), "TAKE IT EASY", 92, WHITE, alpha=255 * ease(seg(t, 0.6, 0.95)) * (1 - rb))
    text(d, (W / 2, 330), "RED =", 92, CARD_R, alpha=255 * rb)
    text(d, (W / 2, 440), "STOP!", 96, WHITE, alpha=255 * rb)
    ob = back(seg(t, off - 0.1, off + 0.3))
    if ob > 0.01:
        pill(d, W / 2, 1250, "YOU'RE OFF!", int(70 * min(1.1, ob)), CARD_R, WHITE, alpha=255 * min(1, ob))


def s7(im, t, D, ctx):
    d = BD(im)
    tw = kw(ctx, "w_twist", D * 0.47)
    s = ease(seg(t, tw - 0.15, tw + 0.3))
    a = ease(seg(t, 0.05, 0.45))
    pill(d, W / 2, 320, "WORLD CUP 1970", 76, YELLOW, alpha=255 * a)
    mx = kw(ctx, "w_mexico", 2.7)
    text(d, (W / 2, 440), "MEXICO", 84, GREEN, alpha=255 * ease(seg(t, mx - 0.1, mx + 0.3)) * (1 - s))
    text(d, (W / 2, 440), "THE TWIST", 84, CARD_R, alpha=255 * s)
    # sombrero-free: two cards fanned out, then red one spotlighted
    k = back(seg(t, 0.2, 0.7))
    card(im, W / 2 - 150, 860, 330 * k, CARD_Y, -14 + 3 * math.sin(t * 2), (0.75 + 0.25 * math.cos(t * 1.2)) if s < 0.5 else 1.0, alpha=1 - 0.6 * s)
    card(im, W / 2 + 150, 860 - 30 * s, 330 * k * (1 + 0.15 * s), CARD_R, 14 - 14 * s + 3 * math.sin(t * 2), 1.0)
    d = BD(im)
    nt = kw(ctx, "w_not", D * 0.63)
    zb = back(seg(t, nt - 0.1, nt + 0.35))
    if zb > 0.01:
        text(d, (W / 2 + 150, 830 - 30 * s), "0", int(220 * min(1.1, zb)), WHITE, stroke=10, alpha=255 * min(1, zb))
        pill(d, W / 2, 1260, "RED CARDS SHOWN: 0", 58, WHITE, NAVY, alpha=255 * min(1, zb))


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.64)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "WHICH CARD", 100, alpha=255 * a)
    text(d, (W / 2, 450), "WOULD YOU GET?", 92, YELLOW, alpha=255 * a)
    k = back(seg(t, 0.1, 0.5))
    card(im, W / 2 - 120, 820 + math.sin(t * 3) * 16, 250 * k, CARD_Y, -10, (0.75 + 0.25 * math.cos(t * 2)))
    card(im, W / 2 + 120, 820 + math.sin(t * 3 + 1.5) * 16, 250 * k, CARD_R, 10, (0.75 + 0.25 * math.cos(t * 2 + 1.5)))
    d = BD(im)
    f_t = kw(ctx, "w_follow", D * 0.33)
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
KEYWORDS = {1: {"traffic": "w_traffic"}, 2: {"no": "w_no"},
            3: {"england": "w_england", "german": "w_german", "sent": "w_sent", "spoke": "w_spoke"},
            4: {"refused": "w_refused", "even": "w_even", "charlton": "w_charlton"},
            5: {"traffic": "w_traffic", "kensington": "w_kensington", "clicked": "w_clicked"},
            6: {"red": "w_red", "off": "w_off"},
            7: {"mexico": "w_mexico", "twist": "w_twist", "not": "w_not"},
            8: {"follow": "w_follow", "now": "w_now"}}
