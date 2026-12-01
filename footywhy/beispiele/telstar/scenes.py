"""Example video: Why is the classic football black and white? (Telstar)"""
import math
from core import *
from PIL import Image, ImageDraw


def s1(im, t, D, ctx):
    k = back(seg(t, 0.0, 0.6))
    R = 300 * k
    bob = math.sin(t * 2.2) * 14
    paste_ball(im, W / 2, 860 + bob, R, rotm(0.4 + t * 1.3, t * 1.8, 0.3))
    d = BD(im)
    a = ease(seg(t, 0.15, 0.55))
    text(d, (W / 2, 330 - (1 - a) * 50), "WHY BLACK", 110, alpha=255 * a)
    text(d, (W / 2, 450 - (1 - a) * 50), "& WHITE?", 110, YELLOW, alpha=255 * a)
    for i, (qx, qy, ph) in enumerate([(190, 760, 0), (880, 700, 1.4), (850, 1120, 2.6), (220, 1110, 3.9)]):
        qa = ease(seg(t, 0.5 + i * 0.15, 0.9 + i * 0.15))
        text(d, (qx, qy + math.sin(t * 3 + ph) * 18), "?", 120, YELLOW if i % 2 else WHITE, alpha=255 * qa)
    # "not about style" stamp
    if ctx.get("w_spoiler") is not None:
        sa = ease(seg(t, ctx["w_spoiler"], ctx["w_spoiler"] + 0.3))
        pill(d, W / 2, 1200, "NOT ABOUT STYLE", 54, RED, WHITE, alpha=255 * sa)

def s2(im, t, D, ctx):
    k = back(seg(t, 0.0, 0.6))
    paste_ball(im, W / 2, 850 + math.sin(t * 2) * 12, 290 * k, rotm(0.5, t * 1.2, 0.2), kind="old")
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    pill(d, W / 2, 360, "BEFORE 1970", 80, YELLOW, alpha=255 * a)
    b = ease(seg(t, D * 0.45, D * 0.45 + 0.4))
    text(d, (W / 2, 1230), "PLAIN BROWN LEATHER", 62, (230, 170, 110), alpha=255 * b)

def s3(im, t, D, ctx):
    k = back(seg(t, 0.0, 0.6))
    gray_t = ctx.get("w_but", D * 0.55)
    g = ease(seg(t, gray_t, gray_t + 0.5))
    bx = 0.5 + 0.3 * math.sin(t * 1.3)
    scr_c = pitch(560, 520, False, (bx, 0.55), rotm(t * 2, t * 3), "old")
    scr = scr_c
    if g > 0:
        scr_g = pitch(560, 520, True, (bx, 0.55), rotm(t * 2, t * 3), "old")
        scr = Image.blend(scr_c, scr_g, g)
    def draw(layer):
        tv(layer, W / 2, 950, 1.0, scr)
    layer = scaled_layer(draw, W / 2, 950, max(0.02, k))
    im.alpha_composite(layer)
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    pill(d, W / 2, 330, "WORLD CUP 1970", 70, YELLOW, alpha=255 * a * (1 - g))
    text(d, (W / 2, 440), "MEXICO", 64, WHITE, alpha=255 * a * (1 - g))
    # LIVE blink
    if g < 1 and k > 0.9 and int(t * 2) % 2 == 0:
        pill(d, W / 2 - 240, 590, "LIVE", 40, RED, WHITE, alpha=255 * (1 - g))
    pill(d, W / 2, 330, "BLACK & WHITE TV", 70, WHITE, alpha=255 * g)
    text(d, (W / 2, 440), "in most homes", 58, (200, 210, 230), alpha=255 * g)

def s4(im, t, D, ctx):
    bx = 0.25 + 0.5 * ease((math.sin(t * 0.9 - 1.5) + 1) / 2)
    scr = pitch(560, 520, True, (bx, 0.5 + 0.15 * math.sin(t * 1.7)), rotm(t * 2, t * 3), "old")
    zoom = 1.0 + 0.06 * ease(seg(t, 0, D))
    def draw(layer):
        tv(layer, W / 2, 950, 1.0, scr)
    im.alpha_composite(scaled_layer(draw, W / 2, 950, zoom))
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 340), "WHERE'S", 100, alpha=255 * a)
    text(d, (W / 2, 450), "THE BALL?", 100, YELLOW, alpha=255 * a)
    p = 1 + 0.08 * math.sin(t * 6)
    text(d, (W / 2 + 340, 1270), "?", int(150 * p), YELLOW, alpha=255 * ease(seg(t, 0.6, 1.0)))

def s5(im, t, D, ctx):
    k = back(seg(t, 0.0, 0.6))
    paste_ball(im, W / 2, 930 + math.sin(t * 2) * 12, 270 * k, rotm(0.3 + t * 0.9, t * 1.4, 0.2))
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 320), "THE TELSTAR", 104, YELLOW, alpha=255 * a)
    t12 = ctx.get("w_twelve", D * 0.45)
    t20 = ctx.get("w_twenty", D * 0.7)
    for (tt, n, cx, black) in [(t12, 12, W / 2 - 230, True), (t20, 20, W / 2 + 230, False)]:
        b = ease(seg(t, tt - 0.1, tt + 0.3))
        if b <= 0:
            continue
        cnt = int(round(n * ease(seg(t, tt, tt + 0.6))))
        cy = 1300 - (1 - b) * 40
        sides = 5 if black else 6
        r = 52
        pts = [(cx - 70 + r * math.cos(-math.pi / 2 + i * 2 * math.pi / sides), cy + r * math.sin(-math.pi / 2 + i * 2 * math.pi / sides)) for i in range(sides)]
        d.rounded_rectangle([cx - 150, cy - 80, cx + 150, cy + 80], radius=40, fill=(10, 20, 40, int(200 * b)), outline=(255, 255, 255, int(120 * b)), width=3)
        d.polygon(pts, fill=(20, 20, 24, int(255 * b)) if black else (240, 240, 235, int(255 * b)), outline=(255, 255, 255, int(255 * b)))
        text(d, (cx + 50, cy), str(cnt), 90, WHITE if black else YELLOW, stroke=6, alpha=255 * b)

def s6(im, t, D, ctx):
    bx = 0.25 + 0.5 * ease((math.sin(t * 1.1 - 1.5) + 1) / 2)
    scr = pitch(560, 520, True, (bx, 0.5 + 0.12 * math.sin(t * 1.9)), rotm(t * 2.5, t * 3.5), "telstar")
    def draw(layer):
        tv(layer, W / 2, 950, 1.0, scr)
    im.alpha_composite(scaled_layer(draw, W / 2, 950, 1.0 + 0.04 * math.sin(t)))
    d = BD(im)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 340), "EASY TO", 100, alpha=255 * a)
    text(d, (W / 2, 450), "SPOT!", 110, GREEN, alpha=255 * a)
    ck = back(seg(t, 0.6, 1.0))
    if ck > 0:
        cx, cy, r = W / 2 + 330, 1260, 80 * ck
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN + (255,))
        d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=(255, 255, 255), width=max(2, int(18 * ck)), joint="curve")
    sp = ctx.get("w_spin")
    if sp is not None:
        b = ease(seg(t, sp - 0.1, sp + 0.3))
        pill(d, W / 2 - 110, 1295, "YOU SEE IT SPIN", 46, YELLOW, alpha=255 * b)

def s7(im, t, D, ctx):
    k = ease(seg(t, 0.0, 0.7))
    ey = 1500 - 200 * k
    paste_ball(im, W / 2, ey, 420, rotm(0.35, t * 0.25, 0.1), kind="earth", shadow=False)
    # satellite orbit
    ang = -math.pi / 2 + 0.6 * math.sin(t * 0.6)
    sx = W / 2 + 330 * math.cos(ang + math.pi / 2) * 0.9
    sy = 780 + 40 * math.sin(t * 1.2)
    d = BD(im)
    sa = ease(seg(t, 0.3, 0.8))
    # signal waves
    for i in range(4):
        ph = (t * 0.9 + i / 4) % 1
        rr = 40 + ph * 330
        d.arc([sx - rr, sy - rr, sx + rr, sy + rr], 60, 120, fill=(255, 210, 63, int(200 * (1 - ph) * sa)), width=8)
    # satellite body (pseudo 3D)
    s = 1.0
    tilt = math.sin(t * 1.5) * 0.15
    def P(x, y):
        return (sx + x * math.cos(tilt) - y * math.sin(tilt), sy + x * math.sin(tilt) + y * math.cos(tilt))
    al = int(255 * sa)
    for side in (-1, 1):
        x0 = side * 60; x1 = side * 230
        d.polygon([P(x0, -45), P(x1, -45), P(x1, 45), P(x0, 45)], fill=(40, 80, 170, al), outline=(150, 190, 255, al))
        for gx in range(1, 4):
            xx = x0 + (x1 - x0) * gx / 4
            d.line([P(xx, -45), P(xx, 45)], fill=(150, 190, 255, al), width=3)
        d.line([P(side * 30, 0), P(x0, 0)], fill=(200, 200, 200, al), width=8)
    ball = sphere(70, rotm(t, t * 1.5), "telstar")
    ball.putalpha(ball.getchannel("A").point(lambda v: int(v * sa)))
    im.alpha_composite(ball, (int(sx - ball.width / 2), int(sy - ball.height / 2)))
    # dish/antenna lines
    d.line([P(0, 70), P(0, 120)], fill=(220, 220, 220, al), width=6)
    a = ease(seg(t, 0.1, 0.5))
    text(d, (W / 2, 330), "TELSTAR =", 96, alpha=255 * a)
    text(d, (W / 2, 440), "TV SATELLITE", 96, YELLOW, alpha=255 * a)
    m = ctx.get("w_literally")
    if m is not None:
        b = ease(seg(t, m - 0.1, m + 0.3))
        pill(d, W / 2, 1080, "MADE FOR TV", 66, RED, WHITE, alpha=255 * b)

def s8(im, t, D, ctx):
    end_t = ctx.get("w_unnecessarily", D * 0.6)
    e = ease(seg(t, end_t - 0.1, end_t + 0.4))
    d = BD(im)
    # bouncing ball
    bounce = abs(math.sin(t * 3.2)) * 120
    paste_ball(im, W / 2, 760 - bounce, 170, rotm(t * 2, t * 2.6), shadow=False)
    d.ellipse([W / 2 - 150 + bounce * 0.4, 950, W / 2 + 150 - bounce * 0.4, 985], fill=(0, 0, 0, 110))
    a = ease(seg(t, 0.05, 0.45)) * (1 - e)
    text(d, (W / 2, 340), "DID YOU", 100, alpha=255 * a)
    text(d, (W / 2, 450), "KNOW THAT?", 100, YELLOW, alpha=255 * a)
    c_t = ctx.get("w_comment", D * 0.25)
    f_t = ctx.get("w_follow", D * 0.4)
    ca = back(seg(t, c_t - 0.1, c_t + 0.3)) * (1 - e)
    if ca > 0.01:
        cx, cy = W / 2 - 210, 1130
        r = 75 * ca
        d.rounded_rectangle([cx - r * 1.3, cy - r, cx + r * 1.3, cy + r * 0.8], radius=r * 0.5, fill=(255, 255, 255, int(255 * min(1, ca))))
        d.polygon([(cx - r * 0.6, cy + r * 0.7), (cx - r * 0.9, cy + r * 1.3), (cx - r * 0.1, cy + r * 0.75)], fill=(255, 255, 255, int(255 * min(1, ca))))
        for i in (-1, 0, 1):
            d.ellipse([cx + i * r * 0.55 - r * 0.15, cy - r * 0.25, cx + i * r * 0.55 + r * 0.15, cy + r * 0.05], fill=(20, 40, 80, 255))
    fa = back(seg(t, f_t - 0.1, f_t + 0.3)) * (1 - e)
    if fa > 0.01:
        p = 1 + 0.05 * math.sin(t * 8)
        cx, cy = W / 2 + 190, 1120
        bw, bh = 300 * fa * p, 110 * fa * p
        d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=bh / 2, fill=RED + (255,))
        if fa > 0.5:
            d.text((cx, cy + 4), "FOLLOW", font=font(int(54 * fa * p)), fill=WHITE, anchor="mm")
    if e > 0:
        text(d, (W / 2, 330 + (1 - e) * 40), "UNNECESSARILY", 92, WHITE, alpha=255 * e)
        text(d, (W / 2, 445 + (1 - e) * 40), "GOOD TO KNOW", 104, YELLOW, alpha=255 * e)
        pill(d, W / 2, 1150, "@footywhy", 60, (255, 255, 255), (10, 20, 40), alpha=255 * e)

SCENES = [s1, s2, s3, s4, s5, s6, s7, s8]
KEYWORDS = {1: {"spoiler": "w_spoiler"}, 3: {"but": "w_but"}, 5: {"twelve": "w_twelve", "twenty": "w_twenty"},
            6: {"spin": "w_spin"}, 7: {"literally": "w_literally"},
            8: {"comment": "w_comment", "follow": "w_follow", "unnecessarily": "w_unnecessarily"}}

