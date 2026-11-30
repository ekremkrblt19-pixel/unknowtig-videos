# "Warum knallt Popcorn?" – 9 Szenen, gebaut mit tools/lib3d.py
import os, math
DURS = [2.442, 3.139, 2.349, 3.928, 2.767, 3.185, 4.067, 4.16, 3.185]     # aus timing.json (ohne Outro)
exec(open(os.environ.get("LIB3D", "tools/lib3d.py"), encoding="utf-8").read())
import bmesh

M_KERN = mat("Kern", (0.95, 0.55, 0.08), rough=0.25)
M_KERN_GLAS = mat("KernGlas", (1.0, 0.7, 0.3), rough=0.08, glass=True)
M_FLOCKE = mat("Flocke", (0.98, 0.93, 0.78), rough=0.6, emit=(1.0, 0.95, 0.8), estr=0.08)
M_WASSER = emis("Wasser", (0.1, 0.5, 1.0), 2.2)
M_DAMPF = emis("Dampf", (0.85, 0.92, 1.0), 1.6)
M_PFANNE = mat("Pfanne", (0.08, 0.08, 0.09), rough=0.3, metal=0.9)

def stage(o, back=(0.35, 0.03, 0.03), fl=(0.05, 0.02, 0.02), key=900):
    """Hintergrund + Boden + Licht für eine Studio-Szene"""
    backdrop(o, back, y=4.0); floor(o, fl, rough=0.3, z=-1.9)
    area(o + Vector((3.5, -5, 4.5)), key, 5, target=o)
    area(o + Vector((-4, -3, 1.5)), key * 0.4, 4, color=(1.0, 0.85, 0.7), target=o)

def kernel(loc, s=1.0, m=M_KERN):
    k = sphere(loc, 0.5, m, seg=48); k.scale = (s * 0.95, s * 0.8, s * 1.15)
    return k

def empty_at(loc):
    bpy.ops.object.empty_add(location=loc); return bpy.context.object

def flake(loc, r=1.0, n=13, seed=1):
    """Popcorn-Flocke aus Kugel-Büscheln, Eltern-Empty zum Bewegen/Skalieren. Gibt (empty, kinder) zurück."""
    rr = random.Random(seed); e = empty_at(loc); kids = []
    for j in range(n):
        d = Vector((rr.uniform(-1, 1), rr.uniform(-0.8, 0.8), rr.uniform(-1, 1)))
        if d.length > 1: d.normalize()
        b = sphere(Vector(loc) + d * r * 0.55, r * rr.uniform(0.38, 0.55), M_FLOCKE, seg=24)
        b.parent = e; b.matrix_parent_inverse = e.matrix_world.inverted(); kids.append(b)
    return e, kids

def halves(loc, s=1.0):
    """zwei Kern-Hälften (links/rechts)"""
    out = []
    for side in (1, -1):
        me = bpy.data.meshes.new("half"); bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=0.5)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(side, 0, 0), clear_inner=True)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("half", me); sc.collection.objects.link(o)
        o.location = loc; o.scale = (s * 0.95, s * 0.8, s * 1.15)
        for p in me.polygons: p.use_smooth = True
        me.materials.append(M_KERN); out.append(o)
    return out

def rings(center, f0, n, step, life, rmax, m, axis_rot=(math.radians(90), 0, 0)):
    """Schallringe, die sich ausbreiten"""
    for j in range(n):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, location=center, rotation=axis_rot)
        t = bpy.context.object; t.data.materials.append(m)
        a = f0 + j * step
        for f, s in ((1, 0.0001), (a, 0.0001), (a + 1, 0.3), (a + life, rmax), (a + life + 1, 0.0001)):
            t.scale = (s,) * 3; t.keyframe_insert("scale", frame=f)

def rise(center, n, f0, f1, m, spread=0.5, height=2.5, r=0.06, seed=3):
    """Dampfpünktchen steigen auf"""
    rr = random.Random(seed)
    for j in range(n):
        st = rr.uniform(f0, f1 - 12); p0 = Vector(center) + Vector((rr.uniform(-spread, spread), rr.uniform(-0.2, 0.2), 0))
        b = sphere(p0, r * rr.uniform(0.7, 1.3), m, seg=10)
        for f, loc, s in ((1, p0, 0.0001), (int(st), p0, 0.0001), (int(st) + 2, p0, 1), (int(st) + 24, p0 + Vector((rr.uniform(-0.4, 0.4), 0, height)), 0.0001)):
            b.location = loc; b.scale = (s,) * 3; b.keyframe_insert("location", frame=f); b.keyframe_insert("scale", frame=f)

# --- 1: HOOK – Korn explodiert sofort zur Flocke, Kamera schießt heran ---
o = SLOT(1); stage(o, back=(0.55, 0.05, 0.03), fl=(0.25, 0.03, 0.02), key=1400)
k1 = kernel(o + Vector((0, 0, 0.4)), 1.3)
k1.keyframe_insert("scale", frame=F(1, 0.35)); k1.scale = (0.0001,) * 3; k1.keyframe_insert("scale", frame=F(1, 0.45))
f1, _ = flake(o + Vector((0, 0, 0.4)), 1.2, seed=11); pop(f1, F(1, 0.35), F(1, 0.6)); spin(f1, 2, 40, F(1, 0.4), RANGES[1][1])
particles_burst(o + Vector((0, 0, 0.4)), 24, C_YEL, F(1, 0.38), life=25, dist=3.0, r=0.07, strength=3, name="b1")
for j, (x, z) in enumerate(((-2.0, 2.1), (2.1, 1.7), (-1.9, -1.2), (2.0, -1.0))):
    e, _ = flake(o + Vector((x, 1.2, z)), 0.45, n=9, seed=20 + j); wobble(e, 0.25); spin(e, 1, 90, RANGES[1][0], RANGES[1][1])
camera(1, o + Vector((0, -10.0, 0.7)), o + Vector((0, 0, 0.4)), lens=35, loc_end=o + Vector((0, -6.5, 0.5)))

# --- 2: Wasser im Korn (gläsernes Korn, blauer Tropfen) ---
o = SLOT(2); stage(o, back=(0.02, 0.06, 0.2), fl=(0.01, 0.02, 0.06), key=800)
k2 = kernel(o + Vector((0, 0, 0.3)), 3.4, M_KERN_GLAS); spin(k2, 2, 25, RANGES[2][0], RANGES[2][1])
drop = sphere(o + Vector((0, 0, 0.2)), 0.55, M_WASSER, seg=48); pop(drop, F(2, 0.1), F(2, 0.5)); wobble(drop, 0.08)
for j in range(10):
    a = j / 10 * 2 * math.pi
    d = sphere(o + Vector((math.cos(a) * 0.95, -0.2, 0.2 + math.sin(a) * 1.2)), 0.08, M_WASSER, seg=12)
    pop(d, F(2, 0.8 + j * 0.06), F(2, 1.0 + j * 0.06))
camera(2, o + Vector((1.0, -10.0, 0.8)), o + Vector((0, 0, 0.2)), lens=35, loc_end=o + Vector((-0.6, -8.8, 0.5)))

# --- 3: Heiße Pfanne, Dampf steigt auf ---
o = SLOT(3); stage(o, back=(0.2, 0.05, 0.02), fl=(0.04, 0.02, 0.01), key=700)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.4, depth=0.18, location=o + Vector((0, 0, -1.1)))
pan = bpy.context.object; pan.data.materials.append(M_PFANNE)
glow = emis("Glut", (1.0, 0.18, 0.02), 1.0); key_strength(glow, [(RANGES[3][0], 0.6), (F(3, 1.5), 3.0)])
bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=0.08, location=o + Vector((0, 0, -1.3)))
bpy.context.object.data.materials.append(glow)
bpy.ops.mesh.primitive_torus_add(major_radius=0.9, minor_radius=0.08, location=o + Vector((0, 0, -1.3)))
bpy.context.object.data.materials.append(glow)
for j, x in enumerate((-1.2, 0.0, 1.2)):
    kk = kernel(o + Vector((x, 0, -0.45 + (0.15 if j == 1 else 0))), 1.4 if j == 1 else 1.0); wobble(kk, 0.03, 4)
rise(o + Vector((0, 0, -0.3)), 26, RANGES[3][0], RANGES[3][1], M_DAMPF, spread=1.4, height=2.6, r=0.11)
camera(3, o + Vector((0, -8.0, 2.0)), o + Vector((0, 0, -0.1)), lens=35, loc_end=o + Vector((0.6, -6.8, 1.4)))

# --- 4: Druck steigt (Dampf tobt im Korn, Pfeile nach außen, Druckbalken) ---
o = SLOT(4); stage(o, back=(0.12, 0.02, 0.04), fl=(0.03, 0.01, 0.02), key=800)
k4 = kernel(o + Vector((-0.4, 0, 0.4)), 3.0, M_KERN_GLAS)
sx, sy, sz = k4.scale; k4.keyframe_insert("scale", frame=RANGES[4][0])
k4.scale = (sx * 1.1, sy * 1.1, sz * 1.08); k4.keyframe_insert("scale", frame=RANGES[4][1]); wobble(k4, 0.02, 3)
rr4 = random.Random(9)
for j in range(22):
    p = o + Vector((-0.4 + rr4.uniform(-0.8, 0.8), rr4.uniform(-0.4, 0.4), 0.4 + rr4.uniform(-1.1, 1.1)))
    d = sphere(p, 0.07, M_DAMPF, seg=10); pop(d, F(4, 0.05 + j * 0.03), F(4, 0.2 + j * 0.03)); wobble(d, 0.25, 3)
M_PF = emis("PfeilRot", C_RED, 2.5)
for j in range(6):
    a = j / 6 * 2 * math.pi + 0.3; c = o + Vector((-0.4, -0.3, 0.4)); dv = Vector((math.cos(a) * 1.0, 0, math.sin(a) * 1.25))
    sh, full, cone = arrow(c + dv * 0.9, c + dv * 1.45, 0.04, M_PF, head=0.25)
    grow(sh, full, F(4, 1.4 + j * 0.06), F(4, 1.8 + j * 0.06)); pop(cone, F(4, 1.6 + j * 0.06), F(4, 1.8 + j * 0.06))
box(o + Vector((2.2, 0, -1.6)), (0.5, 0.5, 0.0001), mat("Rahmen", (0.2, 0.2, 0.22), rough=0.4))
gb = box(o + Vector((2.2, 0, -1.6)), (0.4, 0.4, 3.6), emis("Druck", C_RED, 2.2), bevel=0.02); grow(gb, 3.6, F(4, 0.3), F(4, 3.2))
camera(4, o + Vector((0.3, -10.5, 0.6)), o + Vector((0.3, 0, 0.3)), lens=35, loc_end=o + Vector((0.3, -9.4, 0.5)))

# --- 5: 180 Grad – die Schale reißt auf ---
o = SLOT(5); stage(o, back=(0.3, 0.08, 0.02), fl=(0.06, 0.02, 0.01), key=900)
c5 = o + Vector((0.3, 0, 0.4)); hL, hR = halves(c5, 2.6)
for h, sgn in ((hL, 1), (hR, -1)):
    move(h, [(F(5, 1.35), c5), (F(5, 2.2), c5 + Vector((sgn * 1.1, 0, 0.25)))]); spin(h, 1, sgn * 25, F(5, 1.35), F(5, 2.2))
core = sphere(c5, 0.6, M_FLOCKE, seg=32); pop(core, F(5, 1.35), F(5, 1.9), 1.4)
particles_burst(c5, 26, C_YEL, F(5, 1.35), life=22, dist=2.6, r=0.07, strength=3, name="b5")
th_bg = box(o + Vector((-1.95, 0.2, -1.6)), (0.5, 0.3, 3.4), mat("ThermoGlas", (0.06, 0.06, 0.07), rough=0.3), bevel=0.02)
th = box(o + Vector((-1.95, -0.1, -1.6)), (0.3, 0.3, 3.3), emis("Thermo", C_ORANGE, 2.5), bevel=0.01); grow(th, 3.3, F(5, 0.0), F(5, 1.35))
camera(5, o + Vector((0, -10.0, 0.7)), o + Vector((0, 0, 0.3)), lens=35, loc_end=o + Vector((0, -8.8, 0.5)))

# --- 6: Stärke schäumt heraus und wird zur Flocke ---
o = SLOT(6); stage(o, back=(0.05, 0.12, 0.25), fl=(0.02, 0.04, 0.08), key=900)
c6 = o + Vector((0, 0, 0.2)); a6, b6 = halves(c6 + Vector((0, 0, -0.9)), 1.4)
a6.location += Vector((0.35, 0, 0)); b6.location += Vector((-0.35, 0, 0)); a6.rotation_euler[1] = -0.5; b6.rotation_euler[1] = 0.5
e6, kids6 = flake(c6 + Vector((0, 0, 0.3)), 1.5, n=16, seed=6)
for j, kd in enumerate(kids6):
    t = 0.1 + j * 0.12; pop(kd, F(6, t), F(6, t + 0.35))
spin(e6, 2, 30, RANGES[6][0], RANGES[6][1])
camera(6, o + Vector((0.8, -10.0, 0.4)), o + Vector((0, 0, 0.3)), lens=35, loc_end=o + Vector((-0.4, -8.6, 0.6)))

# --- 7: Der Knall – Dampf strömt aus, Schallringe ---
o = SLOT(7); stage(o, back=(0.02, 0.02, 0.05), fl=(0.01, 0.01, 0.02), key=700)
c7 = o + Vector((0, 0, 0.3)); f7, _ = flake(c7, 1.1, seed=7); wobble(f7, 0.05, 3); spin(f7, 2, -30, RANGES[7][0], RANGES[7][1])
rise(c7 + Vector((0, 0, 0.6)), 30, F(7, 0.2), F(7, 2.0), M_DAMPF, spread=0.6, height=2.2, r=0.08, seed=17)
rings(c7 + Vector((0, -1.0, 0)), F(7, 0.9), 5, 9, 26, 3.0, emis("Schall", (0.3, 0.9, 1.0), 2.5))
camera(7, o + Vector((0, -10.5, 0.6)), c7, lens=35, loc_end=o + Vector((0, -9.0, 0.4)))

# --- 8: Salto auf dem Stärke-Bein ---
o = SLOT(8); stage(o, back=(0.25, 0.12, 0.02), fl=(0.06, 0.03, 0.01), key=900)
base = o + Vector((-1.4, 0, -1.9))
f8, _ = flake(base + Vector((0, 0, 1.25)), 0.9, seed=8)
leg, full = bar(base + Vector((0, 0, 0.0)), base + Vector((0, 0, 0.75)), 0.24, M_FLOCKE)
sz0 = leg.scale.z
for f, s in ((F(8, 0.0), full), (F(8, 1.2), full * 0.45), (F(8, 1.5), full * 1.15), (F(8, 1.6), 0.0001)):
    leg.scale = (1, 1, s) if s > 0.001 else (0.0001,) * 3; leg.keyframe_insert("scale", frame=f)
fl_keys = [(F(8, 0.0), base + Vector((0, 0, 1.25))), (F(8, 1.2), base + Vector((0, 0, 0.9))), (F(8, 1.5), base + Vector((0, 0, 1.45)))]
for j in range(1, 13):
    t = j / 12; p = base + Vector((t * 2.8, 0, 1.45 + 2.6 * math.sin(t * math.pi) - 0.4 * t))
    fl_keys.append((F(8, 1.5 + t * 1.6), p))
move(f8, fl_keys); spin(f8, 1, 500, F(8, 1.5), F(8, 3.1))
for j in range(10):
    t = (j + 1) / 11; p = base + Vector((t * 2.8, 0.3, 1.45 + 2.6 * math.sin(t * math.pi) - 0.4 * t))
    d = sphere(p, 0.05, emis(f"spur{j}", C_YEL, 2.5), seg=10); pop(d, F(8, 1.5 + t * 1.6), F(8, 1.6 + t * 1.6))
camera(8, o + Vector((-0.2, -10.0, 0.4)), o + Vector((0, 0, 0.1)), lens=35, loc_end=o + Vector((0.3, -9.4, 0.5)))

# --- 9: Eimer voller Popcorn, Ringe = Dampf-Knall (Loop zum Anfang) ---
o = SLOT(9); stage(o, back=(0.55, 0.05, 0.03), fl=(0.25, 0.03, 0.02), key=1300)
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.0, radius2=1.45, depth=2.2, location=o + Vector((0, 0, -0.8)))
cup = bpy.context.object; cup.data.materials.append(mat("Becher", (0.9, 0.08, 0.06), rough=0.35))
for j in range(9):
    a = j / 9 * 2 * math.pi
    bar(o + Vector((math.cos(a) * 1.02, math.sin(a) * 1.02, -1.88)), o + Vector((math.cos(a) * 1.47, math.sin(a) * 1.47, 0.28)), 0.12, mat(f"Streifen{j}", (0.95, 0.95, 0.92), rough=0.35), verts=8)
rr9 = random.Random(4)
for j in range(16):
    p = o + Vector((rr9.uniform(-1.1, 1.1), rr9.uniform(-0.8, 0.8), 0.45 + rr9.uniform(0, 0.5)))
    e, _ = flake(p, 0.38, n=8, seed=40 + j)
for j in range(4):
    p0 = o + Vector((rr9.uniform(-0.6, 0.6), 0, 0.6)); e, _ = flake(p0, 0.35, n=8, seed=60 + j)
    move(e, [(F(9, 0.3 + j * 0.5), p0), (F(9, 1.0 + j * 0.5), p0 + Vector(((j - 1.5) * 1.1, -0.5, 2.0)))]); pop(e, F(9, 0.2 + j * 0.5), F(9, 0.35 + j * 0.5))
rings(o + Vector((0, -1.5, 0.9)), F(9, 0.4), 4, 12, 30, 2.6, emis("Schall9", (1.0, 0.9, 0.5), 2.0))
camera(9, o + Vector((0, -7.8, 1.6)), o + Vector((0, 0, 0.3)), lens=35, loc_end=o + Vector((0, -10.5, 2.0)))

run()
