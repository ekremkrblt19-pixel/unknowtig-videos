# Beispiel: "Warum ist der Himmel blau?" – 8 Szenen, gebaut mit tools/lib3d.py
# Lokal testen:  LIB3D=tools/lib3d.py GPU=0 RX=180 RY=320 SAMPLES=8 MODE=test OUT=/tmp/prev TF="60 170" python3 beispiele/himmel/szenen3d.py
import os, math
DURS = [3.0, 3.46, 6.48, 6.67, 4.44, 5.32, 7.87, 11.73]     # aus timing.json (ohne Outro)
exec(open(os.environ.get("LIB3D", "tools/lib3d.py"), encoding="utf-8").read())

use_sky([6, 8], elevations=[(RANGES[6][0], 42), (RANGES[8][0], 22), (F(8, 7.5), 1.5), (RANGES[8][1], 0.6)])

# --- 1: Erde mit Kamerafahrt ---
o = SLOT(1); earth(o)
sphere(o + SUN_DIR * 14, 0.45, emis("SunBall", (1.0, 0.85, 0.55), 25), seg=24)
c, _ = camera(1, o + Vector((5.4, -5.6, 1.0)), o + Vector((0, 0, -0.35)), lens=32, loc_end=o + Vector((1.7, -6.8, 1.0)))

# --- 2: Prisma ---
o = SLOT(2)
bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.8, depth=1.2, location=o + Vector((0, 0, 0.4)))
pr = bpy.context.object; pr.modifiers.new("b", 'BEVEL').width = 0.05
pr.data.materials.append(mat("Glass", (0.8, 0.9, 1.0), rough=0.08, glass=True, emit=(0.4, 0.55, 1.0), estr=0.15))
pr.rotation_euler = (math.radians(90), 0, math.radians(-6)); spin(pr, 2, 12, RANGES[2][0], RANGES[2][1])
beam, full = bar(o + Vector((-2.9, 0, 0.3)), o + Vector((-0.32, 0, 0.42)), 0.05, emis("Beam", (1, 1, 1), 6))
grow(beam, full, F(2, 0.0), F(2, 1.0))
for i, col in enumerate([(1, .08, .08), (1, .35, .03), (1, .85, .08), (.15, .9, .2), (.1, .55, 1), (.15, .2, 1), (.55, .15, 1)]):
    r, full = bar(o + Vector((0.32, 0, 0.42)), o + Vector((2.6, 0, 0.42 + 0.95 - i * 0.32)), 0.06, emis(f"ray{i}", col, 2.2))
    grow(r, full, F(2, 1.05 + i * 0.05), F(2, 2.2 + i * 0.05))
area(o + Vector((0, -4, 5)), 300, 5)
camera(2, o + Vector((-0.3, -10.5, 1.3)), o + Vector((0, 0, 0.3)), lens=40, loc_end=o + Vector((0.3, -9.8, 1.1)))

# --- 3: Wellen (blau kurz, rot lang) ---
o = SLOT(3)
for name, col, z, wl, tin, speed in (("blue", C_BLUE, 1.5, 0.75, 2.0, 2.4), ("red", C_RED, -1.0, 2.3, 3.8, 0.8)):
    wv = wave(name, o + Vector((-40, 0, z)), 0.55, wl, 24, 0.07, emis("W" + name, col, 1.4))
    move(wv, [(F(3, 0), o + Vector((-40, 0, z))), (F(3, tin), o + Vector((-40, 0, z))), (F(3, tin + 0.7), o + Vector((-14, 0, z))),
              (RANGES[3][1], o + Vector((-14 + speed * (DURS[2] - tin - 0.7), 0, z)))], linear=True)
camera(3, o + Vector((-1.2, -10.0, 1.0)), o + Vector((0, 0, 0.3)), lens=36, loc_end=o + Vector((1.0, -9.6, 0.6)))

# --- 4: Moleküle + Licht wird gestreut ---
o = SLOT(4); mm = mat("Mol", (0.55, 0.62, 0.75), rough=0.25, metal=0.2); mols = []
while len(mols) < 13:
    p = Vector((rng.uniform(-2.3, 2.3), rng.uniform(-1.0, 1.5), rng.uniform(-1.6, 2.4)))
    if all((p - q).length > 1.05 for q in mols): mols.append(p)
for i, p in enumerate(mols):
    s = sphere(o + p, 0.26, mm, seg=32); pop(s, F(4, 0.0), F(4, 0.25 + 0.03 * i)); wobble(s, 0.25)
for k in range(9):
    tgt = o + mols[(k * 5) % len(mols)]; f0 = F(4, 3.0 + k * 0.38); start = tgt + Vector((-6, 0, 0.3))
    ph = sphere(start, 0.11, emis(f"p{k}", (1, .75, .2), 8), seg=16)
    for f, loc, s in ((1, start, 1e-4), (f0 - 1, start, 1e-4), (f0, start, 1), (f0 + 16, tgt, 1), (f0 + 17, tgt, 1e-4)):
        ph.location = loc; ph.scale = (s,) * 3; ph.keyframe_insert("location", frame=f); ph.keyframe_insert("scale", frame=f)
    particles_burst(tgt, 7, C_BLUE, f0 + 16, life=40, dist=2.2, r=0.075, strength=8, name=f"b{k}")
area(o + Vector((-2, -5, 5)), 400, 6)
camera(4, o + Vector((0, -10.5, 0.8)), o + Vector((0, 0, 0.4)), loc_end=o + Vector((1.0, -9.0, 1.2)))

# --- 5: Balken rot 1x / blau ~5x ---
o = SLOT(5); floor(o)
for x, col, h, t0, t1 in ((-1.1, C_RED, 0.55, 0.1, 1.3), (1.1, C_BLUE, 0.55 * 5.8, 1.6, 3.6)):
    b = box(o + Vector((x, 0, -1.7)), (1.3, 1.3, 1), mat("bar", col, rough=0.2, emit=col, estr=0.25)); grow(b, h, F(5, t0), F(5, t1))
area(o + Vector((-3, -4, 5)), 500, 6)
camera(5, o + Vector((-1.5, -10.5, 0.2)), o + Vector((0, 0, 0.3)), loc_end=o + Vector((1.2, -10.0, 0.9)))

# --- 6 + 8: Landschaft unter echtem Himmel ---
o = SLOT(6); ground(o); head = person(o, mat("Person", (0.75, 0.75, 0.78), rough=0.5))
marr = emis("Arrow", (0.03, 0.28, 1.0), 1.6)
for i in range(10):
    az = math.radians(-160 + i * 35); el = math.radians(rng.uniform(25, 70))
    d = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
    shaft, full, cone = arrow(head + d * 4.2, head + d * 0.5, 0.035, marr)
    t0 = 0.3 + i * 0.22; grow(shaft, full, F(6, t0), F(6, t0 + 0.6)); pop(cone, F(6, t0 + 0.5), F(6, t0 + 0.65))
    hide_after(shaft, RANGES[6][1]); hide_after(cone, RANGES[6][1])
camera(6, o + Vector((0.6, -5.2, 0.9)), head + Vector((0, 0, 0.9)), lens=26, loc_end=o + Vector((-0.4, -4.6, 0.8)))
camera(8, o + Vector((-4.2, -2.6, 1.0)), o + Vector((6, 1.0, 2.2)), lens=24, loc_end=o + Vector((-3.4, -2.0, 0.9)))

# --- 7: Violett gegen Blau ---
o = SLOT(7); backdrop(o, y=1.2)
mv = mat("Vio", C_VIO, rough=0.2, emit=C_VIO, estr=0.45); mb = mat("Blu", C_BLUE, rough=0.2, emit=C_BLUE, estr=0.45)
for z, win, t0 in ((1.9, "V", 0.4), (0.45, "B", 3.1), (-1.0, "B", 5.3)):
    for x, k, m in ((0.55, "V", mv), (1.9, "B", mb)):
        s = sphere(o + Vector((x, 0, z)), 0.5 if k == win else 0.2, m, seg=40); pop(s, F(7, t0), F(7, t0 + 0.5))
area(o + Vector((-2, -5, 4)), 350, 6)
camera(7, o + Vector((0, -10.5, 0.4)), o + Vector((0, 0, 0.4)), loc_end=o + Vector((0.3, -10.0, 0.6)))

run()
