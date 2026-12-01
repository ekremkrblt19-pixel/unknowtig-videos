"""Why did the whole world listen to an octopus? (Paul, World Cup 2010)"""
import math
from core import *
from lib import *
from PIL import Image, ImageDraw

OCT = (240, 120, 80)
OCT_D = (190, 80, 55)
GER = [(20, 20, 20), (220, 30, 40), (255, 200, 0)]
ESP = [(200, 20, 30), (255, 196, 0), (255, 196, 0), (200, 20, 30)]
NED = [(200, 30, 40), (245, 245, 245), (30, 70, 160)]
WATER = (40, 130, 190)


def kw(ctx, name, default):
    v = ctx.get(name)
    return default if v is None else v


def octopus(im, cx, cy, s, t, alpha=1.0, look=0.0, wave=0.0):
    if s < 0.03 or alpha <= 0.01:
        return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    # tentacles
    for i in range(8):
        base = -0.85 + i * (1.7 / 7)
        x0 = cx + base * 110 * s
        y0 = cy + 60 * s
        pts = []
        for j in range(14):
            u = j / 13
            amp = 40 * s * (1 + (wave if i == 7 else 0) * 2)
            x = x0 + base * 170 * s * u + amp * math.sin(t * 3 + i * 0.9 + u * 4) * u
            y = y0 + 230 * s * u - (wave * 260 * s * u * u if i == 7 else 0)
            pts.append((x, y))
        for j in range(len(pts) - 1):
            wdt = int(max(3, 46 * s * (1 - j / 14)))
            d.line([pts[j], pts[j + 1]], fill=OCT + (255,), width=wdt)
            d.ellipse([pts[j][0] - wdt / 2, pts[j][1] - wdt / 2, pts[j][0] + wdt / 2, pts[j][1] + wdt / 2], fill=OCT + (255,))
        for j in range(3, 12, 3):
            px, py = pts[j]
            r = max(2, 7 * s * (1 - j / 14))
            d.ellipse([px - r, py - r + 8 * s, px + r, py + r + 8 * s], fill=(255, 205, 180, 255))
    # head
    d.ellipse([cx - 150 * s, cy - 230 * s, cx + 150 * s, cy + 100 * s], fill=OCT + (255,))
    d.ellipse([cx - 110 * s, cy - 210 * s, cx - 20 * s, cy - 130 * s], fill=(255, 170, 130, 255))
    for sx in (-1, 1):
        ex, ey = cx + sx * 62 * s, cy - 20 * s
        d.ellipse([ex - 40 * s, ey - 44 * s, ex + 40 * s, ey + 44 * s], fill=(255, 255, 255, 255))
        blink = abs(math.sin(t * 0.8)) > 0.996
        if blink:
            d.line([(ex - 34 * s, ey), (ex + 34 * s, ey)], fill=(40, 20, 20, 255), width=max(2, int(8 * s)))
        else:
            px = ex + look * 16 * s
            d.ellipse([px - 20 * s, ey - 14 * s, px + 20 * s, ey + 26 * s], fill=(30, 20, 30, 255))
            d.ellipse([px - 8 * s, ey - 6 * s, px + 2 * s, ey + 4 * s], fill=(255, 255, 255, 255))
    d.arc([cx - 40 * s, cy + 20 * s, cx + 40 * s, cy + 70 * s], 20, 160, fill=OCT_D + (255,), width=max(2, int(9 * s)))
    if alpha < 1:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(L)


def box(d, cx, cy, s, flag, lid=0.0, alpha=255, mussel=True):
    al = int(alpha)
    if al <= 0 or s < 0.05:
        return
    w, h = 220 * s, 190 * s
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=16 * s, fill=(220, 240, 255, int(al * 0.28)), outline=(230, 245, 255, al), width=max(2, int(6 * s)))
    if mussel:
        d.ellipse([cx - 45 * s, cy + 10 * s, cx + 45 * s, cy + 60 * s], fill=(40, 45, 70, al))
        d.ellipse([cx - 30 * s, cy + 18 * s, cx + 10 * s, cy + 34 * s], fill=(120, 130, 170, al))
    # lid with flag
    ly = y0 - 70 * s * lid
    n = len(flag)
    fw, fh = w * 0.9, 90 * s
    fx0 = cx - fw / 2
    for i, c in enumerate(flag):
        d.rectangle([fx0, ly - fh + i * fh / n, fx0 + fw, ly - fh + (i + 1) * fh / n], fill=c + (al,))
    d.rectangle([fx0, ly - fh, fx0 + fw, ly], outline=(255, 255, 255, al), width=max(2, int(4 * s)))


def tank(d, a):
    al = int(255 * a)
    if al <= 0:
        return
    d.rounded_rectangle([80, 560, W - 80, 1330], radius=40, fill=WATER + (int(70 * a),), outline=(170, 220, 255, int(200 * a)), width=8)
    d.rectangle([90, 1260, W - 90, 1320], fill=(210, 190, 140, int(160 * a)))


def bubbles(d, t, a, x0=120, x1=W - 120, y0=1250, y1=600, n=10):
    for i in range(n):
        ph = (t * 0.35 + i / n) % 1
        x = x0 + (x1 - x0) * ((i * 0.37) % 1) + 12 * math.sin(t * 3 + i)
        y = y0 - (y0 - y1) * ph
        r = 6 + (i % 3) * 5
        d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 240, 255, int(180 * a * (1 - ph))), width=3)


def checkmark(d, cx, cy, r, k, col=GREEN):
    if k <= 0.01:
        return
    r = r * min(1.1, k)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255), width=max(2, int(r * 0.22)), joint="curve")


def s1(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 310 - (1 - a) * 50), "WHY TRUST", 104, alpha=255 * a)
    text(d, (W / 2, 430 - (1 - a) * 50), "AN OCTOPUS?", 104, OCT, alpha=255 * a)
    k = back(seg(t, 0.2, 0.8))
    octopus(im, W / 2, 870 + math.sin(t * 2) * 18, 1.05 * k, t, look=math.sin(t * 1.3))
    d = BD(im)
    bubbles(d, t, k, n=8)
    pa = kw(ctx, "w_paul", D * 0.7)
    b = back(seg(t, pa - 0.1, pa + 0.3))
    if b > 0.01:
        pill(d, W / 2, 1290, "MEET PAUL", int(64 * min(1.1, b)), YELLOW, alpha=255 * min(1, b))


def s2(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330), "OBERHAUSEN", 100, alpha=255 * a)
    pill(d, W / 2, 450, "GERMANY · SEA LIFE AQUARIUM", 44, YELLOW, alpha=255 * a)
    tk = ease(seg(t, 0.2, 0.7))
    tank(d, tk)
    bubbles(d, t, tk)
    tw = kw(ctx, "w_two", D * 0.45)
    bk = ease(seg(t, tw - 0.1, tw + 0.6))
    octopus(im, W / 2, 1020 + math.sin(t * 2) * 10, 0.62 * tk, t, look=math.sin(t * 2))
    d = BD(im)
    fl = kw(ctx, "w_flag", D * 0.8)
    show_flag = ease(seg(t, fl - 0.3, fl + 0.2))
    for sx, fg in ((-1, GER), (1, ESP)):
        if bk > 0:
            by = 520 + 300 * bk
            d.line([(W / 2 + sx * 330, 560), (W / 2 + sx * 330, by - 95 * 0.8 - 90 * 0.8)], fill=(220, 230, 240, int(200 * bk)), width=4)
            box(d, W / 2 + sx * 330, by, 0.8, fg if show_flag > 0.5 else [(200, 210, 225)], alpha=255 * bk)


def s3(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.4))
    text(d, (W / 2, 330), "FIRST BOX", 100, alpha=255 * a)
    text(d, (W / 2, 440), "OPENED = WINNER", 84, YELLOW, alpha=255 * a)
    tank(d, 1)
    bubbles(d, t, 1)
    op = kw(ctx, "w_opened", 1.0)
    mv = ease(seg(t, 0.2, op + 0.2))
    lid = ease(seg(t, op, op + 0.5))
    ox = W / 2 + 230 * mv
    box(d, W / 2 - 300, 930, 0.8, GER)
    box(d, W / 2 + 300, 930, 0.8, ESP, lid=lid)
    octopus(im, ox, 1050 - 40 * mv, 0.6, t, look=mv, wave=mv * 0.6)
    d = BD(im)
    pk = kw(ctx, "w_pick", D * 0.6)
    ck = back(seg(t, pk - 0.1, pk + 0.3))
    checkmark(d, W / 2 + 300, 720, 55, ck)


def s4(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    pill(d, W / 2, 330, "WORLD CUP 2010", 80, YELLOW, alpha=255 * a)
    text(d, (W / 2, 450), "GERMANY'S GAMES", 76, alpha=255 * a)
    s7 = kw(ctx, "w_all", 2.4)
    end = kw(ctx, "w_correctly", 3.9)
    for i in range(7):
        ti = s7 + (end - s7 + 0.3) * i / 6
        k = back(seg(t, ti - 0.1, ti + 0.25))
        col, row = i % 4, i // 4
        cx = W / 2 - 330 + col * 220 + (110 if row == 1 else 0)
        cy = 700 + row * 240
        fa = ease(seg(t, 0.3 + i * 0.08, 0.6 + i * 0.08))
        d.rounded_rectangle([cx - 90, cy - 90, cx + 90, cy + 90], radius=24, fill=(10, 20, 40, int(200 * fa)), outline=(255, 255, 255, int(80 * fa)), width=3)
        checkmark(d, cx, cy, 60, k)
    ev = kw(ctx, "w_even", D * 0.63)
    b = back(seg(t, ev - 0.1, ev + 0.3))
    if b > 0.01:
        pill(d, W / 2, 1250, "EVEN 2 GERMAN DEFEATS", int(54 * min(1.1, b)), RED, WHITE, alpha=255 * min(1, b))
    cnt = sum(1 for i in range(7) if t > s7 + (end - s7 + 0.3) * i / 6)
    if cnt:
        text(d, (W / 2, 1110), f"{cnt} / 7 CORRECT", 70, GREEN, alpha=255)


def pan(d, cx, cy, s, ang, al):
    c, si = math.cos(ang), math.sin(ang)
    P = lambda x, y: (cx + x * c - y * si, cy + x * si + y * c)
    d.polygon([P(-150 * s, -20 * s), P(150 * s, -20 * s), P(120 * s, 40 * s), P(-120 * s, 40 * s)], fill=(50, 55, 65, al))
    d.line([P(150 * s, -10 * s), P(360 * s, -40 * s)], fill=(30, 30, 35, al), width=int(28 * s))


def s5(im, t, D, ctx):
    d = BD(im)
    sp = kw(ctx, "w_spains", D * 0.42)
    s = ease(seg(t, sp - 0.2, sp + 0.3))
    a = ease(seg(t, 0.05, 0.45))
    text(d, (W / 2, 330), "SOME FANS:", 96, alpha=255 * a * (1 - s))
    text(d, (W / 2, 450), "\"EAT HIM!\"", 104, RED, alpha=255 * a * (1 - s))
    text(d, (W / 2, 330), "SPAIN'S PM:", 96, alpha=255 * s)
    text(d, (W / 2, 450), "\"PROTECT HIM!\"", 96, YELLOW, alpha=255 * s)
    shake = math.sin(t * 25) * 10 * (1 - s)
    octopus(im, W / 2 + shake, 900, 0.75, t, look=math.sin(t * 6) * (1 - s))
    d = BD(im)
    pk = back(seg(t, kw(ctx, "w_eaten", 1.6) - 0.3, kw(ctx, "w_eaten", 1.6) + 0.1)) * (1 - s)
    if pk > 0.01:
        pan(d, W / 2 - 150, 1200, 1.1 * min(1, pk), 0.1 * math.sin(t * 8), int(255 * min(1, pk)))
    if s > 0:
        # shield
        cx, cy, r = W / 2 + 320, 1150, 110 * s
        pts = [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy), (cx, cy + r * 1.3), (cx - r, cy)]
        d.polygon(pts, fill=(60, 140, 255, int(255 * s)), outline=(255, 255, 255, int(255 * s)))
        checkmark(d, cx, cy - r * 0.1, r * 0.5, s)
        jk = kw(ctx, "w_joked", D * 0.63)
        jb = ease(seg(t, jk - 0.1, jk + 0.3))
        pill(d, W / 2 - 200, 1320, "(JOKINGLY)", 46, WHITE, NAVY, alpha=255 * jb)


def s6(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45))
    pill(d, W / 2, 330, "THE FINAL", 84, YELLOW, alpha=255 * a)
    tank(d, 1)
    bubbles(d, t, 1)
    pk = kw(ctx, "w_picked", 1.5)
    mv = ease(seg(t, 0.4, pk + 0.2))
    lid = ease(seg(t, pk, pk + 0.5))
    box(d, W / 2 - 300, 900, 0.8, NED)
    box(d, W / 2 + 300, 900, 0.8, ESP, lid=lid)
    w8_ = kw(ctx, "w_eight", D * 0.72)
    la = a * (1 - ease(seg(t, w8_ - 0.3, w8_)))
    text(d, (W / 2 - 300, 690), "NETHERLANDS", 46, alpha=255 * la)
    text(d, (W / 2 + 300, 690), "SPAIN", 50, YELLOW, alpha=255 * la)
    octopus(im, W / 2 + 200 * mv, 1060 - 30 * mv, 0.5, t, look=mv, wave=mv * 0.5)
    d = BD(im)
    won = kw(ctx, "w_won", D * 0.57)
    w8 = kw(ctx, "w_eight", D * 0.72)
    wb = back(seg(t, won - 0.15, won + 0.25))
    if wb > 0.01:
        text(d, (W / 2, 450), "SPAIN WON 1–0", 76, GREEN, alpha=255 * min(1, wb))
    eb = back(seg(t, w8 - 0.1, w8 + 0.35))
    if eb > 0.01:
        confetti(im, t - w8, min(1, eb))
        d = BD(im)
        d.rounded_rectangle([W / 2 - 230, 600, W / 2 + 230, 790], radius=40, fill=(10, 20, 40, int(230 * min(1, eb))))
        text(d, (W / 2, 695), "8 / 8", int(130 * min(1.1, eb)), GREEN, alpha=255 * min(1, eb))


def s7(im, t, D, ctx):
    d = BD(im)
    a = ease(seg(t, 0.05, 0.4))
    an = kw(ctx, "w_and", D * 0.4)
    s = ease(seg(t, an - 0.2, an + 0.3))
    pill(d, W / 2, 330, "THE TWIST", 84, RED, WHITE, alpha=255 * a)
    eu = kw(ctx, "w_euro", 1.3)
    oa = ease(seg(t, 0.0, 0.3)) * (1 - ease(seg(t, eu - 0.3, eu)))
    if oa > 0.01:
        octopus(im, W / 2, 880 + math.sin(t * 6) * 8, 0.8, t, alpha=oa, look=math.sin(t * 8))
        d = BD(im)
        text(d, (W / 2 + 230, 640), "?", 140, YELLOW, alpha=255 * oa)
    b = ease(seg(t, eu - 0.1, eu + 0.3)) * (1 - s)
    if b > 0:
        text(d, (W / 2, 470), "EURO 2008", 90, alpha=255 * b)
        for i in range(6):
            cx = W / 2 - 375 + i * 150
            ok = i not in (1, 5)
            tw = kw(ctx, "w_two", 2.7)
            k = back(seg(t, eu + 0.2 + i * 0.15, eu + 0.5 + i * 0.15)) * (1 - s)
            if k > 0.01:
                if ok:
                    checkmark(d, cx, 800, 55, k)
                else:
                    hl = 1 + 0.15 * ease(seg(t, tw - 0.1, tw + 0.3))
                    r = 55 * min(1.1, k) * hl
                    d.ellipse([cx - r, 800 - r, cx + r, 800 + r], fill=RED + (int(255 * min(1, k)),))
                    d.line([(cx - r * 0.4, 800 - r * 0.4), (cx + r * 0.4, 800 + r * 0.4)], fill=(255, 255, 255, 255), width=10)
                    d.line([(cx - r * 0.4, 800 + r * 0.4), (cx + r * 0.4, 800 - r * 0.4)], fill=(255, 255, 255, 255), width=10)
        tb = ease(seg(t, kw(ctx, "w_wrong", 3.0) - 0.1, kw(ctx, "w_wrong", 3.0) + 0.3)) * (1 - s)
        text(d, (W / 2, 1000), "4 OUT OF 6", 80, YELLOW, alpha=255 * tb)
    if s > 0:
        text(d, (W / 2, 470), "PURE LUCK?", 96, alpha=255 * s)
        # 8 coin flips
        for i in range(8):
            cx = W / 2 - 385 + i * 110
            k = back(seg(t, an + 0.3 + i * 0.12, an + 0.6 + i * 0.12))
            if k > 0.01:
                r = 42 * min(1.1, k)
                d.ellipse([cx - r, 720 - r, cx + r, 720 + r], fill=(232, 190, 80, 255), outline=(255, 230, 150, 255), width=4)
                d.text((cx, 722), "½", font=font(int(40 * min(1, k))), fill=(150, 110, 30, 255), anchor="mm")
        on = kw(ctx, "w_one", D * 0.66)
        ob = back(seg(t, on - 0.1, on + 0.35))
        if ob > 0.01:
            text(d, (W / 2, 950), "1 in 256", int(150 * min(1.1, ob)), YELLOW, stroke=10, alpha=255 * min(1, ob))
            text(d, (W / 2, 1100), "(1/2 × 8 TIMES)", 52, (200, 210, 230), alpha=255 * min(1, ob))


def s8(im, t, D, ctx):
    end_t = kw(ctx, "w_now", D * 0.6)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "WOULD YOU", 100, alpha=255 * a)
    text(d, (W / 2, 450), "TRUST PAUL?", 100, OCT, alpha=255 * a)
    octopus(im, W / 2, 820 + math.sin(t * 2.4) * 16, 0.7, t, look=math.sin(t * 1.5), wave=0.5 + 0.5 * math.sin(t * 5))
    d = BD(im)
    f_t = kw(ctx, "w_follow", D * 0.36)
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
KEYWORDS = {1: {"paul": "w_paul"}, 2: {"two": "w_two", "flag": "w_flag"},
            3: {"opened": "w_opened", "pick": "w_pick"},
            4: {"all": "w_all", "correctly": "w_correctly", "even": "w_even"},
            5: {"eaten": "w_eaten", "spains": "w_spains", "joked": "w_joked"},
            6: {"picked": "w_picked", "won": "w_won", "eight": "w_eight"},
            7: {"euro": "w_euro", "two": "w_two", "wrong": "w_wrong", "and": "w_and", "one": "w_one"},
            8: {"follow": "w_follow", "now": "w_now"}}
