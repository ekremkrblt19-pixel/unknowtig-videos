"""Why is it called soccer? (association -> assoccer -> soccer)"""
import math
from core import *
from lib import *
from PIL import Image, ImageDraw

BROWN = (150, 95, 55)
BLUE = (70, 140, 255)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def word_row(d, cx, cy, parts, size, alpha=255):
    """draw a word made of (text, colour) parts, centred at cx"""
    f = font(size)
    total = sum(d.textlength(p, font=f) for p, _ in parts)
    x = cx - total / 2
    for p, col in parts:
        text(d, (x, cy), p, size, col, anchor="lm", alpha=alpha)
        x += d.textlength(p, font=f)


def rugby_ball(d, cx, cy, r, ang, alpha=255):
    pts = []
    for i in range(40):
        a = i / 40 * 2 * math.pi
        x, y = r * math.cos(a), r * 0.58 * math.sin(a)
        pts.append((cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang)))
    d.polygon(pts, fill=BROWN + (int(alpha),), outline=(60, 35, 20, int(alpha)))
    # lacing
    for j in range(-2, 3):
        x0, y0 = j * r * 0.12, -r * 0.12
        x1, y1 = j * r * 0.12, r * 0.12
        P = lambda x, y: (cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang))
        d.line([P(x0, y0), P(x1, y1)], fill=(245, 240, 230, int(alpha)), width=6)
    P = lambda x, y: (cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang))
    d.line([P(-r * 0.3, 0), P(r * 0.3, 0)], fill=(245, 240, 230, int(alpha)), width=6)


def stamp_x(d, cx, cy, r, k):
    if k <= 0.01:
        return
    r = r * (1.6 - 0.6 * k)
    al = int(255 * min(1, k))
    d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=RED + (al,), width=34)
    d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=RED + (al,), width=34)


def s1(im, t, D, ctx):
    k = back(seg(t, 0.0, 0.6))
    paste_ball(im, W / 2, 890 + math.sin(t * 2.2) * 14, 260 * k, rotm(0.4 + t * 1.3, t * 1.8, 0.3))
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 300 - (1 - a) * 50), "WHY IS FOOTBALL", 84, alpha=255 * a)
    text(d, (W / 2, 400 - (1 - a) * 50), "CALLED \"SOCCER\"", 96, YELLOW, alpha=255 * a)
    text(d, (W / 2, 500 - (1 - a) * 50), "IN AMERICA?", 84, BLUE, alpha=255 * a)
    for i, (qx, qy, ph) in enumerate([(170, 760, 0), (900, 700, 1.4), (880, 1110, 2.6), (200, 1100, 3.9)]):
        qa = ease(seg(t, 0.5 + i * 0.15, 0.9 + i * 0.15))
        text(d, (qx, qy + math.sin(t * 3 + ph) * 18), "?", 120, YELLOW if i % 2 else WHITE, alpha=255 * qa)
    tw = kw(ctx, "w_twist", D * 0.4)
    sa = back(seg(t, tw - 0.05, tw + 0.35))
    if sa > 0.01:
        pill(d, W / 2, 1240, "NOT AN AMERICAN WORD", int(54 * min(1.15, sa)), RED, WHITE, alpha=255 * min(1, sa))


def s2(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 330), "MADE UP", 104, alpha=255 * a)
    text(d, (W / 2, 450), "IN THE USA?", 104, BLUE, alpha=255 * a)
    # US-style card with stars + stripes (generic, no flag reproduction needed)
    c = back(seg(t, 0.2, 0.7))
    eng = kw(ctx, "w_england", D * 0.75)
    e = ease(seg(t, eng - 0.1, eng + 0.4))
    cy = 860 + math.sin(t * 2) * 10
    if c > 0.01:
        cw, ch = 460 * c, 300 * c
        al = int(255 * min(1, c) * (1 - 0.6 * e))
        for i in range(7):
            col = RED if i % 2 == 0 else WHITE
            d.rectangle([W / 2 - cw / 2, cy - ch / 2 + i * ch / 7, W / 2 + cw / 2, cy - ch / 2 + (i + 1) * ch / 7], fill=col + (al,))
        d.rectangle([W / 2 - cw / 2, cy - ch / 2, W / 2 - cw / 2 + cw * 0.42, cy - ch / 2 + ch * 4 / 7], fill=(40, 60, 140, al))
        for r in range(3):
            for q in range(4):
                star(d, W / 2 - cw / 2 + cw * (0.06 + q * 0.1), cy - ch / 2 + ch * (0.1 + r * 0.17), 12 * c, (255, 255, 255, al))
    nd = kw(ctx, "w_didnt", D * 0.4)
    stamp_x(d, W / 2, cy, 170, back(seg(t, nd - 0.05, nd + 0.3)))
    if e > 0:
        pill(d, W / 2, 1210 + (1 - e) * 40, "BORN IN ENGLAND", 66, YELLOW, alpha=255 * e)


def rulebook(d, cx, cy, k, t):
    if k <= 0.01:
        return
    al = int(255 * min(1, k))
    bw, bh = 300 * k, 380 * k
    d.rounded_rectangle([cx - bw / 2 + 14, cy - bh / 2 + 14, cx + bw / 2 + 14, cy + bh / 2 + 14], radius=18, fill=(0, 0, 0, int(al * 0.4)))
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=18, fill=(245, 238, 220, al), outline=(120, 90, 60, al), width=6)
    d.text((cx, cy - bh * 0.36), "LAWS OF", font=font(int(34 * k)), fill=(60, 40, 25, al), anchor="mm")
    d.text((cx, cy - bh * 0.25), "THE GAME", font=font(int(34 * k)), fill=(60, 40, 25, al), anchor="mm")
    n = int(clamp(t / 2.5) * 7) + 1
    for i in range(min(7, n)):
        y = cy - bh * 0.1 + i * bh * 0.075
        d.line([(cx - bw * 0.36, y), (cx + bw * (0.36 - 0.1 * (i % 3)), y)], fill=(130, 110, 90, al), width=6)


def s3(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    switch = kw(ctx, "w_their", D * 0.45)
    s = ease(seg(t, switch - 0.2, switch + 0.3))
    # part 1: 1863 + rulebook
    text(d, (W / 2, 330 - (1 - a) * 40), "1863", 130, YELLOW, alpha=255 * a * (1 - s))
    fa = kw(ctx, "w_football", D * 0.2)
    b = ease(seg(t, fa - 0.1, fa + 0.3))
    text(d, (W / 2, 460), "THE FOOTBALL ASSOCIATION", 58, alpha=255 * b * (1 - s))
    rk = back(seg(t, 0.3, 0.8)) * (1 - s)
    rulebook(d, W / 2, 900 + math.sin(t * 2) * 8, rk, t)
    # part 2: two codes
    if s > 0:
        text(d, (W / 2, 330), "TWO GAMES,", 96, alpha=255 * s)
        text(d, (W / 2, 450), "ONE NAME", 96, YELLOW, alpha=255 * s)
        ass = kw(ctx, "w_association", switch + 0.8)
        rug = kw(ctx, "w_rugby", D * 0.82)
        ka = back(seg(t, ass - 0.1, ass + 0.35))
        kr = back(seg(t, rug - 0.1, rug + 0.35))
        if ka > 0.01:
            paste_ball(im, W / 2 - 230, 840, 140 * ka, rotm(t * 1.5, t * 2))
            d = BD(im)
            text(d, (W / 2 - 230, 1060), "ASSOCIATION", 52, YELLOW, alpha=255 * min(1, ka))
            text(d, (W / 2 - 230, 1130), "FOOTBALL", 52, WHITE, alpha=255 * min(1, ka))
        if kr > 0.01:
            rugby_ball(d, W / 2 + 230, 840, 160 * kr, -0.4 + 0.15 * math.sin(t * 2), alpha=255 * min(1, kr))
            text(d, (W / 2 + 230, 1060), "RUGBY", 52, (230, 170, 110), alpha=255 * min(1, kr))
            text(d, (W / 2 + 230, 1130), "FOOTBALL", 52, WHITE, alpha=255 * min(1, kr))
            text(d, (W / 2, 840), "VS", 70, RED, alpha=255 * min(1, kr))


def typed(d, cx, cy, base, target, k, size, col_new=YELLOW):
    """morph: base word stays, extra letters of target typed in"""
    common = 0
    while common < min(len(base), len(target)) and base[common] == target[common]:
        common += 1
    n = int(round(clamp(k) * (len(target) - common)))
    shown = target[:common + n] if k > 0 else base
    if k <= 0:
        word_row(d, cx, cy, [(base, WHITE)], size)
    else:
        word_row(d, cx, cy, [(target[:common], WHITE), (target[common:common + n], col_new)], size)


def s4(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330 - (1 - a) * 40), "OXFORD", 110, alpha=255 * a)
    pill(d, W / 2, 460, "1880s SLANG", 62, YELLOW, alpha=255 * a)
    # student with speech bubble
    pa = ease(seg(t, 0.3, 0.8))
    player(im, 280, 1080, 0.85, (20, 40, 90), WHITE, "", t, alpha=int(255 * pa))
    d = BD(im)
    # mortarboard hat
    hx, hy = 280 + math.sin(t * 3) * 5, 1080 - 0.85 * 400
    d.polygon([(hx - 90, hy - 20), (hx, hy - 55), (hx + 90, hy - 20), (hx, hy + 15)], fill=(15, 15, 20, int(255 * pa)))
    d.line([(hx + 70, hy - 25), (hx + 85, hy + 40)], fill=YELLOW + (int(255 * pa),), width=6)
    rg = kw(ctx, "w_rugby", D * 0.6)
    ba = back(seg(t, rg - 0.2, rg + 0.2))
    if ba > 0.01:
        bx, by, bw, bh = 700, 820, 520 * min(1, ba), 240 * min(1, ba)
        d.rounded_rectangle([bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2], radius=50, fill=(255, 255, 255, 240))
        d.polygon([(bx - 200, by + bh / 2 - 10), (bx - 300, by + bh / 2 + 90), (bx - 120, by + bh / 2 - 10)], fill=(255, 255, 255, 240))
        if ba > 0.6:
            rr = kw(ctx, "w_rugger", D * 0.8)
            k = seg(t, rr - 0.1, rr + 0.4)
            f = font(100)
            base, target = "RUGBY", "RUGGER"
            if k <= 0:
                d.text((bx, by), base, font=f, fill=NAVY + (255,), anchor="mm")
            else:
                n = int(round(k * 3))
                s1_, s2_ = "RUG", "GER"[:n]
                w1 = d.textlength(s1_, font=f); w2 = d.textlength("GER", font=f)
                x0 = bx - (w1 + w2) / 2
                d.text((x0, by), s1_, font=f, fill=NAVY + (255,), anchor="lm")
                d.text((x0 + w1, by), s2_, font=f, fill=(220, 60, 60, 255), anchor="lm")
    if ba > 0.6:
        rr = kw(ctx, "w_rugger", D * 0.8)
        ra = ease(seg(t, rr + 0.2, rr + 0.6))
        rugby_ball(d, 760, 1170 + math.sin(t * 4) * 10, 110 * ra, 0.3 * math.sin(t * 2), alpha=255 * ra)


def s5(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.4))
    text(d, (W / 2, 330), "AND", 96, alpha=255 * a)
    text(d, (W / 2, 450), "ASSOCIATION?", 104, YELLOW, alpha=255 * a)
    t1 = kw(ctx, "w_first", 1.4)
    t2 = kw(ctx, "w_assoccer", 1.7)
    t3 = kw(ctx, "w_soccer", 2.9)
    # row 1: ASSOCIATION with SOC highlighted
    r1 = ease(seg(t, 0.25, 0.6))
    hl = ease(seg(t, 0.8, 1.2))
    word_row(d, W / 2, 680, [("AS", WHITE), ("SOC", tuple(int(255 - (255 - c) * hl) for c in YELLOW) if hl else WHITE), ("IATION", WHITE)], 96, alpha=255 * r1 * (1 - 0.5 * ease(seg(t, t2, t2 + 0.3))))
    # arrows + steps
    r2 = ease(seg(t, t2 - 0.15, t2 + 0.25))
    if r2 > 0:
        d.polygon([(W / 2 - 30, 770), (W / 2 + 30, 770), (W / 2, 810)], fill=(255, 255, 255, int(255 * r2)))
        word_row(d, W / 2, 890 + (1 - r2) * 30, [("AS", WHITE), ("SOC", YELLOW), ("CER", GREEN)], 96, alpha=255 * r2 * (1 - 0.5 * ease(seg(t, t3, t3 + 0.3))))
    r3 = back(seg(t, t3 - 0.1, t3 + 0.35))
    if r3 > 0.01:
        d.polygon([(W / 2 - 30, 980), (W / 2 + 30, 980), (W / 2, 1020)], fill=(255, 255, 255, int(255 * min(1, r3))))
        p = 1 + 0.04 * math.sin(t * 6)
        word_row(d, W / 2, 1140, [("SOC", YELLOW), ("CER", GREEN)], int(150 * min(1.1, r3) * p), alpha=255 * min(1, r3))


def s6(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330), "\"SOCCER\"", 100, YELLOW, alpha=255 * a)
    text(d, (W / 2, 450), "IN BRITAIN", 96, alpha=255 * a)
    # qualitative usage curve: low pre-war, rises after WW2, peaks 1960-1980, falls after
    x0, x1, yb, yt = 110, 970, 1190, 620
    ga = ease(seg(t, 0.3, 0.7))
    d.line([(x0, yb), (x1, yb)], fill=(255, 255, 255, int(200 * ga)), width=5)
    d.line([(x0, yb), (x0, yt)], fill=(255, 255, 255, int(200 * ga)), width=5)
    years = [1900, 1920, 1940, 1960, 1980, 2000]
    for i, y in enumerate(years):
        xx = x0 + (x1 - x0) * (y - 1900) / 110
        d.text((xx, yb + 40), str(y), font=font(34), fill=(220, 225, 235, int(255 * ga)), anchor="mm")
    def val(yr):
        if yr < 1945: return 0.12 + 0.06 * (yr - 1900) / 45
        if yr < 1960: return 0.18 + 0.67 * (yr - 1945) / 15
        if yr <= 1980: return 0.85 + 0.1 * math.sin((yr - 1960) / 20 * math.pi)
        return max(0.25, 0.85 - 0.6 * (yr - 1980) / 25)
    pr = ease(seg(t, 0.6, kw(ctx, "w_peaked", D * 0.55)))
    pts = []
    for yr in range(1900, 2011, 2):
        if (yr - 1900) / 110 > pr: break
        pts.append((x0 + (x1 - x0) * (yr - 1900) / 110, yb - (yb - yt) * val(yr)))
    # peak band
    pk = kw(ctx, "w_peaked", D * 0.55)
    ba = ease(seg(t, pk - 0.1, pk + 0.4))
    if ba > 0:
        bx0 = x0 + (x1 - x0) * 60 / 110; bx1 = x0 + (x1 - x0) * 80 / 110
        d.rectangle([bx0, yt - 20, bx1, yb], fill=YELLOW + (int(60 * ba),))
        pill(d, (bx0 + bx1) / 2, yt - 10, "PEAK", 44, YELLOW, alpha=255 * ba)
    if len(pts) > 1:
        d.line(pts, fill=GREEN + (255,), width=12, joint="curve")
        lx, ly = pts[-1]
        d.ellipse([lx - 14, ly - 14, lx + 14, ly + 14], fill=WHITE + (255,))
    pa = ease(seg(t, kw(ctx, "w_1960", D * 0.65), kw(ctx, "w_1960", D * 0.65) + 0.4))
    pill(d, W / 2, 1340, "1960 – 1980", 56, WHITE, NAVY, alpha=255 * pa)


def s7(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330 - (1 - a) * 40), "1980s", 120, alpha=255 * a)
    am = kw(ctx, "w_american", D * 0.35)
    b = ease(seg(t, am - 0.1, am + 0.3))
    text(d, (W / 2, 455), "\"TOO AMERICAN\"", 84, BLUE, alpha=255 * b)
    # SOCCER word that gets crossed, FOOTBALL rises
    dr = kw(ctx, "w_dropped", D * 0.65)
    fb = kw(ctx, "w_football", D * 0.75)
    c = ease(seg(t, dr - 0.1, dr + 0.3))
    sa = ease(seg(t, 0.3, 0.7))
    sy = 760 + 30 * c
    word_row(d, W / 2, sy, [("SOCCER", YELLOW)], 130, alpha=255 * sa * (1 - 0.55 * c))
    if c > 0:
        f = font(130); w = d.textlength("SOCCER", font=f)
        d.line([(W / 2 - w / 2 - 20, sy), (W / 2 - w / 2 - 20 + (w + 40) * c, sy)], fill=RED + (255,), width=22)
    fa = back(seg(t, fb - 0.1, fb + 0.35))
    if fa > 0.01:
        paste_ball(im, W / 2 - 380, 1080, 70 * min(1, fa), rotm(t * 2, t * 2.5))
        d = BD(im)
        text(d, (W / 2 + 70, 1080), "FOOTBALL", int(120 * min(1.1, fa)), GREEN, alpha=255 * min(1, fa))
        ck = back(seg(t, fb + 0.3, fb + 0.7))
        if ck > 0:
            cx, cy, r = W / 2, 1270, 60 * ck
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN + (255,))
            d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255), width=max(2, int(14 * ck)), joint="curve")


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.65)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    bounce = abs(math.sin(t * 3.2)) * 90
    paste_ball(im, W / 2, 820 - bounce, 150, rotm(t * 2, t * 2.6), shadow=False)
    d = BD(im)
    d.ellipse([W / 2 - 140 + bounce * 0.4, 985, W / 2 + 140 - bounce * 0.4, 1015], fill=(0, 0, 0, 110))
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "FOOTBALL", 100, GREEN, alpha=255 * a)
    text(d, (W / 2, 450), "OR SOCCER?", 100, YELLOW, alpha=255 * a)
    f_t = kw(ctx, "w_follow", D * 0.42)
    fa = back(seg(t, f_t - 0.1, f_t + 0.3)) * (1 - e)
    if fa > 0.01:
        p = 1 + 0.05 * math.sin(t * 8)
        cx, cy = W / 2, 1120
        bw, bh = 320 * fa * p, 115 * fa * p
        d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=bh / 2, fill=RED + (255,))
        if fa > 0.5:
            d.text((cx, cy + 4), "FOLLOW", font=font(int(56 * fa * p)), fill=WHITE, anchor="mm")
    if e > 0:
        text(d, (W / 2, 330 + (1 - e) * 40), "NOW YOU", 104, WHITE, alpha=255 * e)
        text(d, (W / 2, 445 + (1 - e) * 40), "KNOW WHY", 110, YELLOW, alpha=255 * e)
        pill(d, W / 2, 1140, "@footywhy", 60, (255, 255, 255), (10, 20, 40), alpha=255 * e)


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8]
KEYWORDS = {1: {"twist": "w_twist"}, 2: {"didnt": "w_didnt", "england": "w_england"},
            3: {"football": "w_football", "their": "w_their", "became": "w_association", "rugby": "w_rugby"},
            4: {"rugby": "w_rugby", "rugger": "w_rugger"},
            5: {"first": "w_first", "assoccer": "w_assoccer", "soccer": "w_soccer"},
            6: {"peaked": "w_peaked", "1960": "w_1960"},
            7: {"american": "w_american", "dropped": "w_dropped", "football": "w_football"},
            8: {"follow": "w_follow", "now": "w_now"}}
