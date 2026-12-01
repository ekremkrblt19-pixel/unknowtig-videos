# "Warum ist ein Regenbogen rund?" – 9 Szenen, gebaut mit tools/lib3d.py
import os, math
DURS = [4.625, 2.442, 2.396, 3.278, 3.603, 2.349, 3.185, 4.764, 4.021]   # aus timing.json (ohne Outro)
exec(open(os.environ.get("LIB3D", "tools/lib3d.py"), encoding="utf-8").read())
import bmesh

use_sky([1, 8, 9], elevations=[(1, 18)])

# Regenbogenfarben von außen (rot) nach innen (violett)
RB = [(1.0, 0.03, 0.02), (1.0, 0.25, 0.02), (1.0, 0.75, 0.05), (0.1, 0.8, 0.15), (0.03, 0.3, 1.0), (0.12, 0.08, 0.9), (0.45, 0.1, 1.0)]
RB_M = {}
def rb_mat(k, strength):
    key = (k, strength)
    if key not in RB_M: RB_M[key] = emis(f"rb{k}_{strength}", RB[k], strength)
    return RB_M[key]

def rainbow(center, R, width, strength=2.0, half=False, plane="xz", segs=160):
    """7 Farbringe; plane xz = steht senkrecht vor der Kamera. half = nur obere Hälfte. Gibt Liste der Ringe zurück."""
    rings = []
    for k in range(7):
        r = R - k * width / 7
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=width / 14 * 1.15, major_segments=segs, minor_segments=10,
                                         location=center, rotation=(math.radians(90) if plane == "xz" else 0, 0, 0))
        t = bpy.context.object; bpy.ops.object.shade_smooth()
        if half:
            bm = bmesh.new(); bm.from_mesh(t.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.001], context='VERTS')
            bm.to_mesh(t.data); bm.free()
        t.data.materials.append(rb_mat(k, strength)); rings.append(t)
    return rings

def cam_keys(c, keys):
    """zusätzliche Kamerapositionen [(frame, loc), ...]"""
    for f, p in keys:
        c.location = p; c.keyframe_insert("location", frame=f)

M_PERSON = mat("Person", (0.75, 0.75, 0.78), rough=0.5)
M_DARKPERSON = mat("PersonDark", (0.08, 0.08, 0.1), rough=0.6)
M_GLASS = mat("Drop", (0.75, 0.9, 1.0), rough=0.02, glass=True)
M_WHITE = emis("RayWhite", (1, 1, 0.95), 3.0)
M_SUNRAY = emis("SunRay", (1.0, 0.8, 0.35), 2.5)

# --- 1: HOOK – Regenbogen über Wiese, schnelle Fahrt darauf zu ---
o = SLOT(1); ground(o); person(o + Vector((1.3, 7.0, 0)), M_DARKPERSON)
rb1 = rainbow(o + Vector((0, 45, -2)), 27, 3.6, strength=1.4)
for r in rb1: wobble(r, 0.15)
camera(1, o + Vector((0, -6.0, 1.0)), o + Vector((0, 45, 13)), lens=18, loc_end=o + Vector((0, 2.0, 1.4)))

# --- 2: Bogen auf dunklem Grund, untere Hälfte als Fragezeichen-Punkte ---
o = SLOT(2); backdrop(o, y=1.5)
c2 = o + Vector((0, 0, 0.3))
rb2 = rainbow(c2, 2.3, 0.7, strength=1.6, half=True)
for k, r in enumerate(rb2): pop(r, F(2, 0.0), F(2, 0.15 + k * 0.03))
for k in range(19):
    a = math.radians(180 + 5 + k * 9.44)
    d = sphere(c2 + Vector((math.cos(a) * 2.0, 0, math.sin(a) * 2.0)), 0.06, emis(f"q{k}", (0.9, 0.9, 1.0), 1.5), seg=12)
    pop(d, F(2, 1.0 + k * 0.04), F(2, 1.15 + k * 0.04))
area(o + Vector((0, -5, 4)), 200, 6)
camera(2, o + Vector((1.2, -10.5, 0.8)), c2 + Vector((0, 0, -0.1)), lens=35, loc_end=o + Vector((-0.6, -9.6, 0.4)))

# --- 3: Sonnenlicht fällt in einen Regentropfen ---
o = SLOT(3); backdrop(o, color=(0.02, 0.04, 0.12), y=3.0)
drop3 = sphere(o + Vector((0.4, 0, 0.2)), 1.3, M_GLASS, seg=96); drop3.scale = (1, 1, 0.93)
sun3 = sphere(o + Vector((-3.2, 2.0, 3.4)), 0.9, emis("Sun3", (1.0, 0.75, 0.2), 3.0), seg=32)
for k in range(4):
    p0 = o + Vector((-2.8 + k * 0.15, 1.0, 2.7 - k * 0.35)); p1 = o + Vector((-0.3 + k * 0.3, 0, 0.9 - k * 0.3))
    b, full = bar(p0, p1, 0.035, M_SUNRAY)
    grow(b, full, F(3, 0.05 + k * 0.1), F(3, 0.7 + k * 0.1))
area(o + Vector((-3, -4, 4)), 500, 5, target=o + Vector((0.4, 0, 0.2)))
area(o + Vector((3, 2, -1)), 300, 4, color=(0.6, 0.8, 1.0), target=o + Vector((0.4, 0, 0.2)))
camera(3, o + Vector((0.3, -11.5, 0.9)), o + Vector((-0.2, 0, 0.6)), lens=35, loc_end=o + Vector((0.5, -9.0, 0.5)))

# --- 4: Lichtweg im Tropfen: brechen, spiegeln, in Farben zerlegen ---
o = SLOT(4); backdrop(o, color=(0.02, 0.03, 0.08), y=2.5)
C4, R4 = o + Vector((0.5, 0, 1.0)), 1.45
drop4 = sphere(C4, R4, M_GLASS, seg=96)
def P(ang): return C4 + Vector((math.cos(math.radians(ang)) * R4, -0.0, math.sin(math.radians(ang)) * R4))
A, B, Cc = P(120.7), P(21.1), P(-78.5)
b_in, f_in = bar(A + Vector((-3.6, 0, 0)), A, 0.04, M_WHITE); grow(b_in, f_in, F(4, 0.0), F(4, 0.4))
b_ab, f_ab = bar(A, B, 0.03, M_WHITE); grow(b_ab, f_ab, F(4, 0.45), F(4, 0.9))
b_bc, f_bc = bar(B, Cc, 0.03, M_WHITE); grow(b_bc, f_bc, F(4, 1.15), F(4, 1.6))
flash = sphere(B, 0.12, emis("Flash", (1, 1, 1), 4), seg=16); pop(flash, F(4, 1.1), F(4, 1.3))
for k in range(7):
    ang = math.radians(180 + 47 - k * 2.2)   # rot steiler, violett flacher (übertrieben gespreizt)
    d = Vector((math.cos(ang), 0, math.sin(ang)))
    b, full = bar(Cc, Cc + d * 2.4, 0.03, rb_mat(k, 2.5)); grow(b, full, F(4, 2.0), F(4, 2.6))
area(o + Vector((-2, -4, 4)), 300, 5, target=C4)
area(o + Vector((3, 2, -1)), 200, 4, color=(0.6, 0.8, 1.0), target=C4)
camera(4, o + Vector((0.2, -10.0, 0.5)), o + Vector((0.0, 0, 0.3)), lens=35, loc_end=o + Vector((-0.3, -9.4, 0.3)))

# --- 5: Seitenansicht: Strahl vom Tropfen ins Auge, 42 Grad zur Schattenlinie ---
o = SLOT(5); backdrop(o, color=(0.02, 0.04, 0.1), y=2.0)
floor(o, color=(0.05, 0.08, 0.05), rough=0.8, z=-1.75)
head5 = person(o + Vector((-2.3, 0, -1.75)), M_PERSON)
a_anti = math.radians(-12)
d_anti = Vector((math.cos(a_anti), 0, math.sin(a_anti)))
d_drop = Vector((math.cos(a_anti + math.radians(42)), 0, math.sin(a_anti + math.radians(42))))
dropP = head5 + d_drop * 4.3
drop5 = sphere(dropP, 0.28, M_GLASS, seg=48); pop(drop5, F(5, 0.0), F(5, 0.25))
for k in range(3):   # Sonnenstrahlen kommen von hinten-oben, parallel zur Schattenlinie
    p1 = dropP + Vector((0, 0.05, 0.12 - k * 0.12)); p0 = p1 - d_anti * 4.6
    b, full = bar(p0, p1, 0.025, M_SUNRAY); grow(b, full, F(5, 0.05 + k * 0.08), F(5, 0.7 + k * 0.08))
for k in range(7):   # farbiger Strahl vom Tropfen zum Auge
    off = Vector((0, 0.01 * k, (k - 3) * 0.02))
    b, full = bar(dropP + off, head5 + off * 0.2, 0.012, rb_mat(k, 2.5)); grow(b, full, F(5, 0.9), F(5, 1.5))
ln, fl = bar(head5, head5 + d_anti * 5.0, 0.015, emis("Anti", (0.8, 0.8, 0.9), 1.2)); grow(ln, fl, F(5, 1.4), F(5, 1.8))
for k in range(15):   # Winkelbogen
    a = a_anti + math.radians(42) * k / 14
    d = sphere(head5 + Vector((math.cos(a) * 1.3, -0.05, math.sin(a) * 1.3)), 0.045, emis(f"arc{k}", C_YEL, 3), seg=10)
    pop(d, F(5, 1.9 + k * 0.03), F(5, 2.05 + k * 0.03))
area(o + Vector((-1, -5, 4)), 300, 6, target=o)
camera(5, o + Vector((0.2, -11.5, 0.5)), o + Vector((-0.1, 0, 0.3)), lens=35, loc_end=o + Vector((-0.2, -10.6, 0.3)))

# --- 6: Schatten vom Kopf: Lichtquelle -> Kopf -> Schattenpunkt ---
o = SLOT(6)
fl6 = floor(o, color=(0.55, 0.5, 0.42), rough=0.8, z=0)
head6 = person(o, M_PERSON)
L6 = o + Vector((3.2, 0.3, 3.6))
bpy.ops.object.light_add(type='POINT', location=L6); pl = bpy.context.object; pl.data.energy = 2500; pl.data.shadow_soft_size = 0.05
sun6 = sphere(L6, 0.35, emis("Sun6", (1.0, 0.75, 0.2), 3.0), seg=32); sun6.visible_shadow = False
s = (head6.z - o.z) / (L6.z - head6.z); S6 = head6 + (head6 - L6) * s; S6.z = o.z + 0.02
b, full = bar(L6, S6, 0.02, emis("ShadowLine", (1.0, 0.85, 0.4), 2.0)); grow(b, full, F(6, 0.0), F(6, 0.6))
bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.04, location=S6)
mk = bpy.context.object; mk.data.materials.append(emis("Mark", C_YEL, 3.0)); pop(mk, F(6, 0.7), F(6, 1.0)); wobble(mk, 0.03)
area(o + Vector((-2, -5, 5)), 120, 6, target=o)
camera(6, o + Vector((-0.4, -8.0, 4.6)), o + Vector((-1.0, 0, 0.6)), lens=35, loc_end=o + Vector((-1.4, -7.0, 3.8)))

# --- 7: Alle Tropfen im 42-Grad-Winkel bilden einen Kreis (Kegel aus Strahlen) ---
o = SLOT(7); backdrop(o, color=(0.015, 0.02, 0.06), y=6.0)
eye7 = o + Vector((0, -3.0, -0.2))
sphere(eye7, 0.18, emis("Eye", (1, 1, 1), 2.5), seg=24)
ringC = o + Vector((0, 0.3, -0.2)); Rr = 3.3 * math.tan(math.radians(42)) * 0.85
N = 28
for k in range(N):
    a = 2 * math.pi * k / N
    p = ringC + Vector((math.cos(a) * Rr, 0, math.sin(a) * Rr))
    d = sphere(p, 0.11, emis(f"dr{k}", (0.5, 0.75, 1.0), 1.5), seg=16); pop(d, F(7, 0.0), F(7, 0.15))
    b, full = bar(eye7, p, 0.01, emis(f"cone{k}", (0.85, 0.85, 1.0), 1.4)); grow(b, full, F(7, 0.3 + k * 0.045), F(7, 0.6 + k * 0.045))
rb7 = rainbow(ringC + Vector((0, 0.15, 0)), Rr + 0.3, 0.6, strength=1.8)
for r in rb7: pop(r, F(7, 2.0), F(7, 2.4))
area(o + Vector((-3, -6, 4)), 300, 6, target=o)
c7, _ = camera(7, o + Vector((-6.5, -10.0, 2.6)), o + Vector((0, -0.6, -0.2)), lens=35, loc_end=o + Vector((-2.0, -12.0, 1.2)))

# --- 8: Boden verdeckt die untere Hälfte – von oben ganzer Kreis ---
o = SLOT(8); g8 = ground(o)
bpy.ops.mesh.primitive_plane_add(size=900, location=o + Vector((0, 0, -0.01))); g8b = bpy.context.object
g8b.data.materials.append(mat("Grass8", (0.035, 0.07, 0.03), rough=0.9))
rb8 = rainbow(o + Vector((0, 50, 0)), 17, 2.8, strength=1.6)
_before = set(bpy.data.objects)
person(o + Vector((-0.8, 0.5, 0)), M_DARKPERSON)
for _p in set(bpy.data.objects) - _before: hide_after(_p, F(8, 2.0))
# Boden verschwindet ab "Im Flugzeug" (sinkt weg), Kamera steigt
for gobj in (g8, g8b):
    move(gobj, [(F(8, 1.9), gobj.location.copy()), (F(8, 2.6), gobj.location + Vector((0, 0, -400)))])
# Wolkendecke weit unten, damit die untere Hälfte vor hellem Grund steht
bpy.ops.mesh.primitive_plane_add(size=40000, location=o + Vector((0, 0, -60))); clouds = bpy.context.object
clouds.data.materials.append(mat("Clouds", (0.5, 0.55, 0.65), rough=0.9))
c8, t8 = camera(8, o + Vector((0, -6.0, 1.3)), o + Vector((0, 50, 7.5)), lens=20)
c8.data.clip_end = 60000
cam_keys(c8, [(F(8, 0.0), o + Vector((0, -6.0, 1.3))), (F(8, 1.9), o + Vector((0, -3.5, 1.5))), (F(8, 3.0), o + Vector((0, -16.0, 6.0))), (F(8, DURS[7]), o + Vector((0, -20.0, 7.0)))])
t8.location = o + Vector((0, 50, 7.5)); t8.keyframe_insert("location", frame=F(8, 1.9))
t8.location = o + Vector((0, 50, 0.5)); t8.keyframe_insert("location", frame=F(8, 3.0))
for gobj in (g8, g8b): hide_after(gobj, F(8, 2.7))

# --- 9: Zurück zum Anfang: Person vor dem Bogen, Kamera fährt zurück ---
o = SLOT(9); ground(o)
person(o + Vector((-0.5, 2.0, 0)), M_DARKPERSON); person(o + Vector((0.6, 2.4, 0)), M_DARKPERSON)
rb9 = rainbow(o + Vector((0, 48, -1)), 22, 3.2, strength=1.6)
camera(9, o + Vector((0.3, -2.5, 1.0)), o + Vector((0, 45, 9.5)), lens=22, loc_end=o + Vector((-0.3, -6.0, 1.3)))

# Szene 6: Sonnenlampe aus (eigene Punktlampe), danach wieder an
for f, v in ((RANGES[6][0], 0.0), (RANGES[7][0], 2.0)):
    SUN.data.energy = v; SUN.data.keyframe_insert("energy", frame=f)
for fc in all_fcurves(SUN.data):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# Punktlampe von Szene 6 nur dort an
for f, v in ((1, 0.0), (RANGES[6][0], 2500.0), (RANGES[7][0], 0.0)):
    pl.data.energy = v; pl.data.keyframe_insert("energy", frame=f)
for fc in all_fcurves(pl.data):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

run()
