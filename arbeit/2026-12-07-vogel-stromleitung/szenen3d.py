# "Warum kann ein Vogel auf der Stromleitung sitzen?" – 9 Szenen, gebaut mit tools/lib3d.py
import os, math
DURS = [4.4, 3.2, 2.6, 3.0, 3.6, 2.9, 3.0, 4.0, 5.2]   # vorläufig, wird nach TTS aus timing.json ersetzt
exec(open(os.environ.get("LIB3D", "tools/lib3d.py"), encoding="utf-8").read())

use_sky([1, 8, 9], elevations=[(1, 35)])

M_WIRE = mat("Wire", (0.75, 0.76, 0.78), rough=0.3, metal=1.0)
M_MAST = mat("Mast", (0.45, 0.46, 0.48), rough=0.5, metal=0.6)
M_INS = mat("Insul", (0.55, 0.25, 0.12), rough=0.2)
M_ZAP = emis("Zap", (1.0, 0.8, 0.15), 3.0)
M_ZAPB = emis("ZapB", (0.3, 0.7, 1.0), 3.0)
M_RED = emis("Red", (1.0, 0.06, 0.03), 2.5)
M_GRN = emis("Grn", (0.1, 0.9, 0.25), 2.5)

def bird(loc, s=1.0, body=(0.25, 0.42, 0.85), belly=(0.95, 0.85, 0.6), wings_open=False, beak=(1.0, 0.6, 0.1),
         legs_len=0.18, name="b"):
    """Kleiner Singvogel (Kugelform) mit Füßen bei loc. Gibt Liste der Teile zurück."""
    x, y, z = loc; L = legs_len * s
    mb, mbe, mk = mat(name + "B", body, rough=0.6), mat(name + "Be", belly, rough=0.6), mat(name + "K", beak, rough=0.4)
    parts = []
    b = sphere((x, y, z + L + 0.28 * s), 0.3 * s, mb, seg=32); b.scale = (1.25, 0.9, 1.0); parts.append(b)
    be = sphere((x + 0.06 * s, y - 0.12 * s, z + L + 0.22 * s), 0.22 * s, mbe, seg=24); be.scale = (1.2, 0.8, 1.0); parts.append(be)
    h = sphere((x + 0.3 * s, y, z + L + 0.58 * s), 0.19 * s, mb, seg=24); parts.append(h)
    for ex in (-0.13, 0.13):
        e = sphere((x + 0.4 * s, y + ex * 0.9 * s, z + L + 0.63 * s), 0.035 * s, mat(name + "E", (0.01, 0.01, 0.01), rough=0.1), seg=12)
        parts.append(e)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.06 * s, depth=0.18 * s, location=(x + 0.53 * s, y, z + L + 0.56 * s),
                                    rotation=(0, math.radians(90), 0))
    k = bpy.context.object; k.data.materials.append(mk); parts.append(k)
    t, _ = bar((x - 0.3 * s, y, z + L + 0.3 * s), (x - 0.7 * s, y, z + L + 0.15 * s), 0.07 * s, mb, verts=12); t.scale.x = 2.2; parts.append(t)
    for wy in (-1, 1):
        if wings_open:
            w_ = sphere((x - 0.05 * s, y + wy * 0.75 * s, z + L + 0.4 * s), 0.5 * s, mb, seg=24); w_.scale = (0.55, 1.0, 0.12)
        else:
            w_ = sphere((x - 0.1 * s, y + wy * 0.22 * s, z + L + 0.32 * s), 0.25 * s, mb, seg=24); w_.scale = (1.3, 0.35, 0.8)
        parts.append(w_)
    for fy in (-0.09, 0.09):
        lg, _ = bar((x + 0.02 * s, y + fy * s, z), (x + 0.02 * s, y + fy * s, z + L + 0.1 * s), 0.022 * s, mk, verts=8); parts.append(lg)
    return parts

def rot_group(parts, pivot, deg):
    """Teile um eine gemeinsame senkrechte Achse drehen (über ein Eltern-Empty)."""
    bpy.ops.object.empty_add(location=pivot); e = bpy.context.object
    for p in parts:
        p.parent = e; p.matrix_parent_inverse = e.matrix_world.inverted()
    e.rotation_euler.z = math.radians(deg); return e

def wire_x(p0, length, r=0.05, m=None):
    o, full = bar(p0, Vector(p0) + Vector((length, 0, 0)), r, m or M_WIRE, verts=24); return o

def pulses(p0, p1, n, f0, f1, m, r=0.07, name="p"):
    """Leuchtende Strompunkte wandern von p0 nach p1 (versetzt)."""
    p0, p1 = Vector(p0), Vector(p1); objs = []
    span = f1 - f0
    for j in range(n):
        o = sphere(p0, r, m, seg=12)
        a = f0 + int(span * j / n * 0.6)
        move(o, [(a, p0), (a + int(span * 0.45), p1)], linear=True); objs.append(o)
    return objs

def mast(base, h=7.0, arm=2.4):
    """Mittelspannungsmast mit Querträger; Leitungen hängen auf Isolatoren. Gibt Querträger-Höhe zurück."""
    bar(base, Vector(base) + Vector((0, 0, h)), 0.16, M_MAST)
    top = Vector(base) + Vector((0, 0, h - 0.4))
    bar(top + Vector((0, -arm, 0)), top + Vector((0, arm, 0)), 0.09, M_MAST, verts=12)
    for yy in (-arm + 0.3, 0.0, arm - 0.3):
        bar(top + Vector((0, yy, 0)), top + Vector((0, yy, 0.45)), 0.08, M_INS, verts=12)
    return top

# --- 1: HOOK – Vogel auf Leitung vor blauem Himmel, schnelle Fahrt auf ihn zu ---
o = SLOT(1); ground(o)
for k, zz in enumerate((5.0, 5.9)):
    wire_x(o + Vector((-60, 0.4 * k, zz)), 120, r=0.045)
B1 = o + Vector((0, 0, 5.045))
for p in bird(B1, 1.0, name="b1"): wobble(p, 0.01, 6)
bird(o + Vector((2.6, 0.4, 5.945)), 0.85, body=(0.85, 0.3, 0.15), name="b1b")
bird(o + Vector((-3.0, 0, 5.045)), 0.9, body=(0.2, 0.2, 0.22), belly=(0.85, 0.85, 0.85), name="b1c")
mast(o + Vector((9, 0.2, 0)), h=6.6)
pulses(o + Vector((-14, 0, 5.0)), o + Vector((14, 0, 5.0)), 6, F(1, 0.0), F(1, DURS[0]), M_ZAP, r=0.06, name="p1")
camera(1, o + Vector((1.2, -5.0, 4.6)), B1 + Vector((0.1, 0, 0.5)), lens=35, loc_end=o + Vector((0.5, -2.6, 5.2)))

# --- 2: Zehntausende Volt – Leitung knistert, dunkler Hintergrund ---
o = SLOT(2); backdrop(o, color=(0.01, 0.015, 0.04), y=3.0)
wire_x(o + Vector((-20, 0, 0)), 40, r=0.06)
B2 = o + Vector((0.3, 0, 0.06))
for p in bird(B2, 1.1, name="b2"): wobble(p, 0.01, 6)
pulses(o + Vector((-6, 0, 0)), o + Vector((6, 0, 0)), 14, F(2, 0.0), F(2, DURS[1]), M_ZAP, r=0.13, name="p2")
for k, x in enumerate((-2.2, 2.4, -1.0, 1.4)):
    particles_burst(o + Vector((x, 0, 0)), 10, (1.0, 0.85, 0.3), F(2, 0.3 + k * 0.6), life=16, dist=1.3, r=0.06, strength=3, name=f"z2{k}")
area(o + Vector((-2, -5, 4)), 400, 5, target=o)
camera(2, o + Vector((-1.5, -6.5, 1.6)), B2 + Vector((0, 0, 0.5)), lens=35, loc_end=o + Vector((1.2, -6.0, 1.0)))

# --- 3: Blanker Draht – Nahaufnahme: verdrillte Metalllitzen, Vogelfüße greifen zu ---
o = SLOT(3); backdrop(o, color=(0.03, 0.05, 0.1), y=3.0)
R3 = 0.45
core = wire_x(o + Vector((-12, 0, 0)), 24, r=R3 * 0.4)
for k in range(8):
    a = 2 * math.pi * k / 8
    cu = bpy.data.curves.new(f"str{k}", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = R3 * 0.22; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); n = 240; sp.points.add(n - 1)
    for i in range(n):
        xx = -12 + 24 * i / (n - 1); ph = a + xx * 1.1
        sp.points[i].co = (xx, math.cos(ph) * R3 * 0.62, math.sin(ph) * R3 * 0.62, 1)
    so = bpy.data.objects.new(f"str{k}", cu); sc.collection.objects.link(so); so.location = o; cu.materials.append(M_WIRE)
M_FOOT = mat("Foot3", (1.0, 0.6, 0.1), rough=0.4)
for fx in (-0.5, 0.5):
    bar(o + Vector((fx, 0, R3 + 3.0)), o + Vector((fx, 0, R3 + 0.05)), 0.09, M_FOOT, verts=12)
    for toe in (-1, 0, 1):
        t, full = bar(o + Vector((fx, 0, R3 + 0.05)), o + Vector((fx + toe * 0.35, -0.55, -0.1)), 0.05, M_FOOT, verts=8)
        grow(t, full, F(3, 0.0), F(3, 0.4))
area(o + Vector((-3, -5, 4)), 500, 5, target=o)
area(o + Vector((4, -3, -2)), 200, 4, color=(0.6, 0.8, 1.0), target=o)
camera(3, o + Vector((-3.0, -4.8, 1.3)), o + Vector((0, 0, 0.4)), lens=35, loc_end=o + Vector((1.5, -4.4, 0.9)))

# --- 4: Strom fließt nur von hoch nach niedrig (zwei Säulen, Punkte fließen) ---
o = SLOT(4); backdrop(o, color=(0.02, 0.025, 0.06), y=2.0); floor(o, color=(0.03, 0.04, 0.08), z=-1.6)
hi = box(o + Vector((-1.6, 0, -1.6)), (1.2, 1.2, 1), emis("Hi", (1.0, 0.7, 0.1), 1.5), bevel=0.08)
lo = box(o + Vector((1.6, 0, -1.6)), (1.2, 1.2, 1), emis("Lo", (0.1, 0.4, 1.0), 1.5), bevel=0.08)
for bx, hh in ((hi, 3.6), (lo, 0.9)):
    bx.scale = (1.2, 1.2, 0.001); bx.keyframe_insert("scale", frame=F(4, 0.0))
    bx.scale = (1.2, 1.2, hh); bx.keyframe_insert("scale", frame=F(4, 0.5))
pulses(o + Vector((-1.0, -0.2, 2.1)), o + Vector((1.2, -0.2, -0.6)), 9, F(4, 0.7), F(4, DURS[3]), M_ZAP, r=0.1, name="p4")
area(o + Vector((0, -6, 4)), 300, 6, target=o)
camera(4, o + Vector((0, -10.5, 0.6)), o + Vector((0, 0, 0.3)), lens=35, loc_end=o + Vector((0.6, -9.6, 0.4)))

# --- 5: Beide Füße am selben Draht – zwei gleich hohe Säulen über den Füßen ---
o = SLOT(5); backdrop(o, color=(0.015, 0.02, 0.05), y=2.5)
wire_x(o + Vector((-20, 0, -1.2)), 40, r=0.06)
B5 = o + Vector((0, 0, -1.14))
rot_group(bird(B5, 1.6, name="b5"), B5, -90)
for k, fx in enumerate((-0.144, 0.144)):
    rg = sphere(o + Vector((fx, -0.05, -1.14)), 0.13, emis(f"ft{k}", C_YEL, 3), seg=16); pop(rg, F(5, 0.2), F(5, 0.45))
    cx = -1.6 if k == 0 else 1.6
    c = box(o + Vector((cx, 0.6, -1.2)), (0.4, 0.4, 1), emis(f"eq{k}", C_YEL, 2.0), bevel=0.04)
    c.scale = (0.4, 0.4, 0.001); c.keyframe_insert("scale", frame=F(5, 0.5))
    c.scale = (0.4, 0.4, 2.6); c.keyframe_insert("scale", frame=F(5, 1.2))
bar_eq, full_eq = bar(o + Vector((-1.6, 0.6, 1.45)), o + Vector((1.6, 0.6, 1.45)), 0.05, emis("eqline", (1, 1, 1), 2.5), verts=12)
grow(bar_eq, full_eq, F(5, 1.4), F(5, 1.8))
area(o + Vector((-2, -5, 4)), 400, 5, target=o)
camera(5, o + Vector((0.4, -9.5, 0.6)), o + Vector((0, 0, 0.2)), lens=35, loc_end=o + Vector((-0.4, -8.8, 0.5)))

# --- 6: Strom fließt einfach am Vogel vorbei (Seitenansicht, Punkte unter dem Vogel durch) ---
o = SLOT(6); backdrop(o, color=(0.01, 0.02, 0.05), y=3.0)
wire_x(o + Vector((-25, 0, -0.6)), 50, r=0.07)
B6 = o + Vector((0, 0, -0.53))
for p in bird(B6, 1.4, body=(0.85, 0.3, 0.15), name="b6"): wobble(p, 0.01, 6)
pulses(o + Vector((-8, 0, -0.6)), o + Vector((8, 0, -0.6)), 12, F(6, 0.0), F(6, DURS[5]), M_ZAP, r=0.11, name="p6")
area(o + Vector((-2, -5, 4)), 400, 5, target=o)
camera(6, o + Vector((-3.5, -8.0, 0.8)), o + Vector((0, 0, 0.2)), lens=35, loc_end=o + Vector((2.5, -8.0, 0.6)))

# --- 7: Gefährlich: Draht UND geerdeter Mast gleichzeitig (großer Vogel mit offenen Flügeln) ---
o = SLOT(7)
bpy.ops.mesh.primitive_plane_add(size=60, location=o + Vector((4.0, 0, 0)), rotation=(0, math.radians(90), 0))
bpy.context.object.data.materials.append(mat("Back7", (0.02, 0.02, 0.05), rough=0.6))
o = o; floor(o, color=(0.04, 0.05, 0.04), z=-4.0)
top7 = mast(o + Vector((0, 0.5, -4.0)), h=6.0, arm=2.2)
wz = top7.z + 0.5
for yy in (-1.9, 0.0, 1.9):
    bar(Vector((top7.x - 15, o.y + 0.5 + yy, wz)), Vector((top7.x + 15, o.y + 0.5 + yy, wz)), 0.04, M_WIRE, verts=12)
big = bird(Vector((top7.x, o.y + 0.5 - 0.95, top7.z + 0.09)), 1.5, body=(0.3, 0.22, 0.15), belly=(0.7, 0.6, 0.45),
           wings_open=True, beak=(0.95, 0.8, 0.2), legs_len=0.05, name="b7")
rot_group(big, Vector((top7.x, o.y + 0.5 - 0.95, top7.z)), 180)
gnd = sphere(o + Vector((0, 0.5, -3.95)), 0.6, emis("Gnd", C_GREEN, 1.5), seg=24); gnd.scale = (1, 1, 0.1)
particles_burst(Vector((top7.x, o.y + 0.5 - 1.9, wz)), 22, (1.0, 0.85, 0.3), F(7, 1.4), life=20, dist=1.6, r=0.05, strength=3, name="z7")
flash7 = sphere(Vector((top7.x, o.y + 0.5 - 1.9, wz)), 0.35, emis("Fl7", (1, 0.9, 0.5), 3.0), seg=16); pop(flash7, F(7, 1.35), F(7, 1.5))
area(o + Vector((-7, -3, 5)), 700, 6, target=o)
camera(7, o + Vector((-10.5, -1.5, 1.4)), o + Vector((0, -0.2, 0.6)), lens=35, loc_end=o + Vector((-9.5, 1.0, 1.0)))

# --- 8: Störche an "Killermasten" – Storch auf Masttraverse, rote Warnringe ---
o = SLOT(8); ground(o)
top8 = mast(o + Vector((0, 0, 0)), h=7.0, arm=2.4)
for yy in (-2.1, 0.0, 2.1):
    bar(Vector((top8.x - 40, yy, top8.z + 0.5)), Vector((top8.x + 40, yy, top8.z + 0.5)), 0.04, M_WIRE, verts=12)
S8 = Vector((top8.x, -1.2, top8.z + 0.09))
M_SW, M_SB, M_SR = mat("StW", (0.92, 0.92, 0.9), rough=0.6), mat("StB", (0.02, 0.02, 0.02), rough=0.6), mat("StR", (0.85, 0.1, 0.05), rough=0.4)
for fy in (-0.12, 0.12):
    bar(S8 + Vector((fy, 0, 0)), S8 + Vector((fy, 0, 1.0)), 0.035, M_SR, verts=8)
st_body = sphere(S8 + Vector((0, 0, 1.3)), 0.45, M_SW, seg=32); st_body.scale = (0.75, 1.5, 0.75)
st_neck, _ = bar(S8 + Vector((0, 0.45, 1.4)), S8 + Vector((0, 0.7, 2.1)), 0.09, M_SW, verts=12)
st_head = sphere(S8 + Vector((0, 0.72, 2.15)), 0.15, M_SW, seg=24)
st_beak, _ = bar(S8 + Vector((0, 0.82, 2.12)), S8 + Vector((0, 1.45, 1.95)), 0.04, M_SR, verts=8)
for wy in (-1, 1):
    wg = sphere(S8 + Vector((wy * 1.1, -0.1, 1.45)), 0.6, M_SB, seg=24); wg.scale = (1.6, 0.6, 0.12)
    wg.rotation_euler.y = math.radians(-wy * 12)
    ww = sphere(S8 + Vector((wy * 0.6, 0, 1.45)), 0.5, M_SW, seg=24); ww.scale = (1.2, 0.8, 0.14)
for k in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.6 + k * 0.6, minor_radius=0.035, location=top8 + Vector((0, 0, 0.2)))
    rr = bpy.context.object; rr.data.materials.append(M_RED); pop(rr, F(8, 0.8 + k * 0.25), F(8, 1.1 + k * 0.25))
camera(8, o + Vector((-6.5, -7.0, 4.5)), S8 + Vector((0, 0, 0.6)), lens=35, loc_end=o + Vector((-2.5, -9.0, 7.5)))

# --- 9: Zurück zum Anfang: viele Vögel chillen auf der Leitung, Kamera fährt zurück ---
o = SLOT(9); ground(o)
for k, zz in enumerate((5.0, 5.9)):
    wire_x(o + Vector((-60, 0.4 * k, zz)), 120, r=0.045)
cols = [(0.25, 0.42, 0.85), (0.85, 0.3, 0.15), (0.2, 0.2, 0.22), (0.2, 0.6, 0.3), (0.9, 0.75, 0.15)]
for k in range(9):
    xx = -6 + k * 1.5 + (0.3 if k % 2 else 0)
    zz, yy = (5.045, 0) if k % 3 else (5.945, 0.4)
    for p in bird(o + Vector((xx, yy, zz)), 0.9, body=cols[k % 5], name=f"b9{k}"):
        wobble(p, 0.008, 8)
mast(o + Vector((9, 0.2, 0)), h=6.6)
pulses(o + Vector((-14, 0, 5.0)), o + Vector((14, 0, 5.0)), 6, F(9, 0.0), F(9, DURS[8]), M_ZAP, r=0.06, name="p9")
camera(9, o + Vector((0.5, -3.5, 5.2)), o + Vector((0, 0, 5.4)), lens=35, loc_end=o + Vector((0.0, -11.0, 4.0)))

run()
