"""Why is a football match 90 minutes long?"""
import math
from core import *
from lib import *

NAVY = (10, 20, 40)
BLUE = (90, 160, 255)
PAPER = (244, 236, 214)
INK = (60, 45, 30)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def heads(d, l1, l2, t, c2=YELLOW, s1=100, s2=104):
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330 - (1 - a) * 50), l1, s1, alpha=255 * a)
    text(d, (W / 2, 445 - (1 - a) * 50), l2, s2, c2, alpha=255 * a)
    return a


def stopwatch(d, cx, cy, r, frac, a, label=None, col=YELLOW):
    """stopwatch face; frac = filled share of 90 minutes (0..1)"""
    A = int(255 * a)
    d.rounded_rectangle([cx - 40, cy - r - 75, cx + 40, cy - r - 25], radius=12, fill=(200, 205, 215, A))
    d.rectangle([cx - 18, cy - r - 30, cx + 18, cy - r + 5], fill=(200, 205, 215, A))
    d.ellipse([cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], fill=(200, 205, 215, A))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(14, 26, 48, A))
    if frac > 0.001:
        d.pieslice([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], -90, -90 + 360 * frac, fill=col[:3] + (int(A * 0.35),))
        d.arc([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], -90, -90 + 360 * frac, fill=col[:3] + (A,), width=18)
    for i in range(18):
        ang = math.radians(-90 + i * 20)
        r0 = r - 30 if i % 3 else r - 50
        d.line([(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)), (cx + (r - 14) * math.cos(ang), cy + (r - 14) * math.sin(ang))], fill=(255, 255, 255, A), width=6)
    ang = math.radians(-90 + 360 * frac)
    d.line([(cx, cy), (cx + (r - 60) * math.cos(ang), cy + (r - 60) * math.sin(ang))], fill=RED + (A,), width=12)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=RED + (A,))
    if label:
        text(d, (cx, cy + r * 0.45), label, int(r * 0.32), WHITE, stroke=6, alpha=A)


def clock(d, cx, cy, r, hours, a):
    """analog wall clock; hours e.g. 3.0 -> 3 o'clock"""
    A = int(255 * a)
    d.ellipse([cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16], fill=(90, 60, 35, A))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PAPER + (A,))
    for i in range(12):
        ang = math.radians(-90 + i * 30)
        d.line([(cx + (r - 40) * math.cos(ang), cy + (r - 40) * math.sin(ang)), (cx + (r - 12) * math.cos(ang), cy + (r - 12) * math.sin(ang))], fill=INK + (A,), width=8)
    ha = math.radians(-90 + (hours % 12) * 30)
    ma = math.radians(-90 + (hours % 1) * 360)
    d.line([(cx, cy), (cx + r * 0.5 * math.cos(ha), cy + r * 0.5 * math.sin(ha))], fill=INK + (A,), width=18)
    d.line([(cx, cy), (cx + r * 0.78 * math.cos(ma), cy + r * 0.78 * math.sin(ma))], fill=INK + (A,), width=10)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=RED + (A,))


def book(d, cx, cy, w, h, a, title_lines, col=(150, 30, 40)):
    A = int(255 * a)
    d.rounded_rectangle([cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 + 14, cy + h / 2 + 14], radius=20, fill=(0, 0, 0, int(A * 0.4)))
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=20, fill=col + (A,))
    d.rectangle([cx - w / 2, cy - h / 2, cx - w / 2 + 40, cy + h / 2], fill=tuple(int(c * 0.7) for c in col) + (A,))
    d.rounded_rectangle([cx - w / 2 + 70, cy - h / 2 + 40, cx + w / 2 - 30, cy + h / 2 - 40], radius=10, outline=(235, 200, 110, A), width=5)
    n = len(title_lines)
    for i, s in enumerate(title_lines):
        y = cy - (n - 1) * 40 + i * 80
        d.text((cx + 20, y), s, font=font(58), fill=(235, 200, 110, A), anchor="mm")


def s1(im, t, D, ctx):
    d = BD(im)
    a = heads(d, "WHY 90", "MINUTES?", t, s1=116, s2=116)
    fr = ease(seg(t, 0.2, 2.4))
    stopwatch(d, W / 2, 930, 280, fr, a, f"{int(round(90 * fr))}'")
    sp = kw(ctx, "w_simple", D * 0.75)
    b = back(seg(t, sp - 0.6, sp - 0.2))
    if b > 0.01:
        pill(d, W / 2, 1310, "SURPRISINGLY SIMPLE", int(56 * max(0.3, b)), RED, WHITE, alpha=255 * min(1, b))


def flask(d, cx, cy, a):
    A = int(255 * a)
    d.rectangle([cx - 35, cy - 170, cx + 35, cy - 60], fill=(200, 230, 255, int(A * 0.5)), outline=(255, 255, 255, A), width=6)
    d.polygon([(cx - 35, cy - 60), (cx + 35, cy - 60), (cx + 130, cy + 110), (cx - 130, cy + 110)], fill=(200, 230, 255, int(A * 0.5)), outline=(255, 255, 255, A))
    d.polygon([(cx - 85, cy + 30), (cx + 85, cy + 30), (cx + 130, cy + 110), (cx - 130, cy + 110)], fill=GREEN + (int(A * 0.85),))
    d.rounded_rectangle([cx - 50, cy - 190, cx + 50, cy - 165], radius=8, fill=(255, 255, 255, A))


def s2(im, t, D, ctx):
    d = BD(im)
    heads(d, "NOT SCIENCE...", "A DEAL", t)
    sc = kw(ctx, "w_scientists", D * 0.25)
    fa = ease(seg(t, 0.1, 0.5)) * (1 - ease(seg(t, sc + 0.6, sc + 1.0)))
    bob = math.sin(t * 3) * 10
    if fa > 0.01:
        flask(d, W / 2, 900 + bob, fa)
        x = ease(seg(t, sc + 0.1, sc + 0.4)) * fa
        if x > 0:
            r = 150 * x
            d.line([(W / 2 - r, 900 - r), (W / 2 + r, 900 + r)], fill=RED + (int(255 * fa),), width=26)
            d.line([(W / 2 - r, 900 + r), (W / 2 + r, 900 - r)], fill=RED + (int(255 * fa),), width=26)
    ag = kw(ctx, "w_agreed", D * 0.55)
    k = ease(seg(t, ag - 0.6, ag + 0.3))
    if k > 0.01:
        gap = 330 - 120 * ease(seg(t, ag, ag + 1.0))
        player(im, W / 2 - gap, 1000, 0.95, RED, WHITE, "A", t, alpha=int(255 * k))
        player(im, W / 2 + gap, 1000, 0.95, BLUE, WHITE, "B", t + 1, alpha=int(255 * k))
        d = BD(im)
        tw = kw(ctx, "w_two", D * 0.7)
        b = back(seg(t, tw - 0.1, tw + 0.3))
        if b > 0.01:
            pill(d, W / 2, 1310, "AGREED BY 2 TEAMS", int(54 * max(0.3, b)), YELLOW, alpha=255 * min(1, b))


def s3(im, t, D, ctx):
    d = BD(im)
    heads(d, "EARLY RULES:", "NO TIME LIMIT", t, s2=96)
    k = back(seg(t, 0.15, 0.6))
    if k > 0.01:
        cx, cy = W / 2, 880
        s = max(0.3, k)
        w, h = 700 * s, 520 * s
        A = 255 * min(1, k)
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=26, fill=PAPER + (int(A),))
        text(d, (cx, cy - h / 2 + 70 * s), "THE RULES", int(60 * s), INK, stroke=0, alpha=A)
        for i in range(3):
            y = cy - h / 2 + (150 + i * 60) * s
            d.line([(cx - w / 2 + 60 * s, y), (cx + w / 2 - (60 + 120 * (i % 2)) * s, y)], fill=(150, 135, 110, int(A)), width=int(12 * s))
        text(d, (cx - 70 * s, cy + 170 * s), "LENGTH:", int(62 * s), INK, stroke=0, alpha=A)
        p = 1 + 0.12 * math.sin(t * 5)
        text(d, (cx + 170 * s, cy + 165 * s), "???", int(78 * s * p), RED, stroke=0, alpha=A)
    tm = kw(ctx, "w_teams", D * 0.6)
    b = back(seg(t, tm - 0.1, tm + 0.3))
    if b > 0.01:
        pill(d, W / 2, 1290, "TEAMS DECIDE BEFORE KICK-OFF", int(48 * max(0.3, b)), YELLOW, alpha=255 * min(1, b))


def s4(im, t, D, ctx):
    d = BD(im)
    heads(d, "31 MARCH", "1866", t, s2=130)
    cy = 900
    lt = kw(ctx, "w_london", D * 0.5)
    ba = ease(seg(t, 0.2, 0.6)) * (1 - ease(seg(t, lt - 0.3, lt + 0.1)))
    if ba > 0.01:
        bounce = abs(math.sin(t * 3.2)) * 160
        paste_ball(im, W / 2, cy + 60 - bounce, 110 * ba, rotm(t * 2, t * 3), shadow=False)
        d = BD(im)
    for lab, col, key, side in (("LONDON", RED, "w_london", -1), ("SHEFFIELD", BLUE, "w_sheffield", 1)):
        tt = kw(ctx, key, D * (0.5 if side < 0 else 0.6))
        k = ease(seg(t, tt - 0.1, tt + 0.35))
        if k <= 0.01:
            continue
        x = W / 2 + side * (265 + (1 - k) * 300)
        d.rounded_rectangle([x - 175, cy - 100, x + 175, cy + 100], radius=30, fill=col + (int(255 * k),))
        d.text((x, cy + 3), lab, font=font(fit(d, lab, 300, 62)), fill=WHITE + (int(255 * k),), anchor="mm")
    v = ease(seg(t, kw(ctx, "w_sheffield", D * 0.6), kw(ctx, "w_sheffield", D * 0.6) + 0.3))
    if v > 0.01:
        text(d, (W / 2, cy), "VS", int(70 + 10 * math.sin(t * 4)), YELLOW, alpha=255 * v)
    bt = kw(ctx, "w_battersea", D * 0.72)
    b = ease(seg(t, bt - 0.1, bt + 0.4))
    if b > 0.01:
        # little park: grass strip + trees
        y0 = 1120 + (1 - b) * 40
        d.rounded_rectangle([140, y0, W - 140, y0 + 110], radius=30, fill=(46, 126, 54, int(255 * b)))
        for i in range(5):
            tx = 230 + i * 155
            d.ellipse([tx - 45, y0 - 50, tx + 45, y0 + 30], fill=(30, 95, 45, int(255 * b)))
        pill(d, W / 2, y0 + 55, "BATTERSEA PARK", 48, WHITE, NAVY, alpha=255 * b)


def s5(im, t, D, ctx):
    d = BD(im)
    heads(d, "THE DEAL:", "90 MINUTES", t, s2=110)
    ko = kw(ctx, "w_kickoff", D * 0.4)
    fw = kw(ctx, "w_final", D * 0.6)
    hrs = 3.0 + 1.5 * ease(seg(t, ko + 0.3, fw + 0.9))
    a = ease(seg(t, 0.1, 0.5))
    clock(d, W / 2, 880, 250, hrs, a)
    k1 = ease(seg(t, ko - 0.1, ko + 0.3))
    k2 = ease(seg(t, fw - 0.1, fw + 0.3))
    if k1 > 0.01:
        pill(d, 300, 1260, "KICK-OFF 3:00", 46, GREEN, NAVY, alpha=255 * k1)
    if k2 > 0.01:
        pill(d, W - 300, 1260, "WHISTLE 4:30", 46, RED, WHITE, alpha=255 * k2)


def s6(im, t, D, ctx):
    d = BD(im)
    a = heads(d, "IT STUCK.", "", t)
    yt = kw(ctx, "w_1897", D * 0.2)
    y = back(seg(t, yt - 0.1, yt + 0.3))
    if y > 0.01:
        text(d, (W / 2, 450), "1897", int(130 * max(0.3, y)), YELLOW, alpha=255 * min(1, y))
    k = ease(seg(t, 0.3, 0.8))
    book(d, W / 2, 900 + (1 - k) * 60 + math.sin(t * 2) * 6, 620, 560, k, ["LAWS", "OF THE", "GAME"])
    st = kw(ctx, "w_90", D * 0.4)
    s = seg(t, st - 0.05, st + 0.25)
    if s > 0:
        sc = 1 + 1.2 * (1 - ease(s))
        al = 255 * ease(s)
        cx, cy = W / 2 + 40, 1170
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(L)
        f = font(int(78 * sc))
        tw = ld.textlength("90 MINUTES", font=f)
        hh = 110 * sc
        ld.rounded_rectangle([cx - tw / 2 - 30 * sc, cy - hh / 2, cx + tw / 2 + 30 * sc, cy + hh / 2], radius=16, outline=(230, 50, 50, int(al)), width=int(10 * sc))
        ld.text((cx, cy), "90 MINUTES", font=f, fill=(230, 50, 50, int(al)), anchor="mm")
        im.alpha_composite(L.rotate(-6, center=(cx, cy)))
    ot = kw(ctx, "w_official", D * 0.7)
    o = ease(seg(t, ot - 0.1, ot + 0.3))
    if o > 0.01:
        pill(BD(im), W / 2, 1310, "OFFICIAL", 54, GREEN, NAVY, alpha=255 * o)


def s7(im, t, D, ctx):
    d = BD(im)
    heads(d, "THE TWIST?", "", t, s1=116)
    k = back(seg(t, kw(ctx, "w_law", D * 0.25) - 0.2, kw(ctx, "w_law", D * 0.25) + 0.2))
    cx, cy = W / 2, 880
    if k > 0.01:
        s = max(0.3, k)
        A = 255 * min(1, k)
        w, h = 900 * s, 560 * s
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=26, fill=PAPER + (int(A),))
        text(d, (cx, cy - 200 * s), "LAWS OF THE GAME, 1897", int(42 * s), (150, 30, 40), stroke=0, alpha=A)
        text(d, (cx, cy - 100 * s), "\u201cThe duration of the game", int(50 * s), INK, stroke=0, alpha=A)
        text(d, (cx, cy - 30 * s), "shall be 90 minutes,", int(50 * s), INK, stroke=0, alpha=A)
        un = kw(ctx, "w_unless", D * 0.5)
        hl = ease(seg(t, un - 0.1, un + 0.5))
        if hl > 0.01:
            d.rounded_rectangle([cx - 400 * s, cy + 50 * s, cx - 400 * s + 800 * s * hl, cy + 190 * s], radius=14, fill=(255, 210, 63, int(200 * min(1, k))))
        text(d, (cx, cy + 85 * s), "unless otherwise", int(54 * s), INK, stroke=0, alpha=A)
        text(d, (cx, cy + 155 * s), "mutually agreed.\u201d", int(54 * s), INK, stroke=0, alpha=A)
    ot = kw(ctx, "w_otherwise", D * 0.8)
    b = back(seg(t, ot - 0.1, ot + 0.3))
    if b > 0.01:
        pill(d, W / 2, 1290, "TEAMS COULD STILL CHOOSE", int(50 * max(0.3, b)), RED, WHITE, alpha=255 * min(1, b))


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.75)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "HOW LONG", 100, alpha=255 * a)
    text(d, (W / 2, 450), "WOULD YOU PICK?", 92, YELLOW, alpha=255 * a)
    fr = (math.sin(t * 1.2) * 0.5 + 0.5) * 0.7 + 0.15
    stopwatch(d, W / 2, 860, 220, fr, 1.0, f"{int(round(90 * fr))}'")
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
KEYWORDS = {1: {"simple": "w_simple"}, 2: {"scientists": "w_scientists", "agreed": "w_agreed", "two": "w_two"},
            3: {"teams": "w_teams"}, 4: {"london": "w_london", "sheffield": "w_sheffield", "battersea": "w_battersea"},
            5: {"kickoff": "w_kickoff", "final": "w_final"}, 6: {"1897": "w_1897", "90": "w_90", "official": "w_official"},
            7: {"law": "w_law", "unless": "w_unless", "otherwise": "w_otherwise"}, 8: {"follow": "w_follow", "now": "w_now"}}
