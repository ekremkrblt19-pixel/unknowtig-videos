# Testszene für den erweiterten Baukasten (Figur mit Gelenken, Hüpfen, Plopp, Konfetti, Wischschwenk, Kamerakreis)
import os, math
DURS = [3.5, 3.5, 3.5, 3.5]
exec(open(os.environ.get("LIB3D", "tools/lib3d.py"), encoding="utf-8").read())

use_sky([4], elevations=[(1, 35)])
M_FIG = mat("Figur", (0.85, 0.85, 0.9), rough=0.45)
M_KERN = mat("Korn", (0.55, 0.25, 0.05), rough=0.35)
M_POP = mat("Popcorn", (1.0, 0.93, 0.75), rough=0.8, emit=(1.0, 0.9, 0.6), estr=0.15)
M_PAN = mat("Pfanne", (0.08, 0.08, 0.09), rough=0.3, metal=0.8)
M_HOT = emis("Hitze", C_ORANGE, 2.0)

def studio(o):
    floor(o, color=(0.03, 0.04, 0.08)); backdrop(o, color=(0.03, 0.04, 0.09), y=4)
    area(o + Vector((-3, -4, 5)), 900, size=5, target=o)
    area(o + Vector((4, -2, 3)), 400, size=4, color=(1, 0.8, 0.6), target=o)

def popcorn(center, r=0.28):
    """Popcorn = Haufen kleiner Kugeln unter einem Leer-Objekt"""
    bpy.ops.object.empty_add(location=center); root = bpy.context.object
    for j in range(9):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized() * r * 0.6
        b = sphere(Vector(center) + d, r * rng.uniform(0.45, 0.7), M_POP, seg=16)
        bpy.context.view_layer.update(); b.parent = root; b.matrix_parent_inverse = root.matrix_world.inverted()
    return root

# --- 1: Figur winkt, schaut aufs Maiskorn, zuckt mit den Schultern ---
o = SLOT(1); studio(o)
fig = figure(o + Vector((-0.6, 0, -1.7)), M_FIG)
pan, _ = bar(o + Vector((0.9, 0, -1.7)), o + Vector((0.9, 0, -1.55)), 0.55, M_PAN, verts=48)
k1 = sphere(o + Vector((0.9, 0, -1.43)), 0.1, M_KERN, seg=24)
pop_in(k1, F(1, 0.0), 8, 1.0)
fig.wave(F(1, 0.1), times=2)
fig.look(F(1, 1.6), 35)
fig.shrug(F(1, 2.0), 18)
camera(1, o + Vector((0.2, -6.5, 0.2)), o + Vector((0.2, 0, -0.6)), lens=35, loc_end=o + Vector((0.4, -5.6, 0.0)), whip=True)

# --- 2: Nahaufnahme: Korn wird heiß, zittert, PLOPP -> Popcorn hüpft ---
o = SLOT(2); studio(o)
bar(o + Vector((0, 0, -1.7)), o + Vector((0, 0, -1.5)), 1.6, M_PAN, verts=64)
glow, _ = bar(o + Vector((0, 0, -1.72)), o + Vector((0, 0, -1.69)), 1.7, M_HOT, verts=64)
key_strength(M_HOT, [(F(2, 0.0), 0.0), (F(2, 1.0), 2.5)])
k2 = sphere(o + Vector((0, 0, -1.2)), 0.3, M_KERN, seg=32); pop_in(k2, F(2, 0.0), 6)
shake(k2, F(2, 0.6), F(2, 1.5), amp=0.05, speed=0.8)
pop_out(k2, F(2, 1.5), 3)
pc = popcorn(o + Vector((0, 0, -1.0)), 0.55); pop_in(pc, F(2, 1.55), 7, 1.0)
puff(o + Vector((0, 0, -1.1)), F(2, 1.55), n=8, r=0.3, dist=1.0)
pc.location = o + Vector((0, 0, -0.95)); squash_bounce(pc, F(2, 1.85), height=1.1, bounces=2, period=16)
spin(pc, 1, 200, F(2, 1.6), F(2, 3.5))
c2, _ = camera(2, o + Vector((0, -6, 0.4)), o + Vector((0, 0, -0.7)), lens=40, whip=True)
punch_in(c2, F(2, 1.5), 55, 5); cam_shake(c2, F(2, 1.5), F(2, 1.9), 0.06)

# --- 3: Viele Körner ploppen nacheinander, Kamera kreist ---
o = SLOT(3); studio(o)
bar(o + Vector((0, 0, -1.7)), o + Vector((0, 0, -1.5)), 1.8, M_PAN, verts=64)
pcs = []
for j in range(7):
    a = 2 * math.pi * j / 7; p = o + Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, -1.15))
    q = popcorn(p, 0.3); pcs.append(q)
stagger(pcs, F(3, 0.2), step=5, dur=7)
for j, q in enumerate(pcs):
    squash_bounce(q, F(3, 0.2) + j * 5 + 4, height=0.9 + 0.2 * (j % 3), bounces=2, period=14)
camera_orbit(3, o + Vector((0, 0, -1.2)), 5.5, 2.6, 250, 310, lens=35, target_z=0.1)

# --- 4: Draußen: Figur jubelt, Konfetti, Kamera fährt ran ---
o = SLOT(4); ground(o + Vector((0, 0, -1.7)))
fig4 = figure(o + Vector((0, 0, -1.7)), M_FIG)
fig4.walk(F(4, 0.0), F(4, 1.0), o + Vector((0.5, 0, -1.7)))
fig4.cheer(F(4, 1.1), 30)
confetti(o + Vector((0.5, -0.3, 0.2)), F(4, 1.2), n=50, spread=2.6, up=1.6, fall=3.2, life=55)
c4, _ = camera(4, o + Vector((0.3, -7, 0.3)), o + Vector((0.3, 0, -0.6)), lens=35, loc_end=o + Vector((0.4, -5.2, 0.1)), whip=True)

run()
