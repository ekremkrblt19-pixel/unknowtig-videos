# "Warum sieht man den Mond manchmal auch tagsüber?" – 8 Szenen, gebaut mit tools/lib3d.py
import os, math
DURS = [4.994, 5.319, 5.644, 4.762, 5.644, 8.152, 5.551, 5.783]     # aus timing.json (ohne Outro)
exec(open(os.environ.get("LIB3D", "tools/lib3d.py"), encoding="utf-8").read())

use_sky([1, 6, 8], elevations=[(1, 35), (RANGES[6][0], 40), (RANGES[8][0], 28)])

def moon_mat(name, estr=0.0, scale=6.0):
    """graues, fleckiges Mondmaterial"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8
    cr = n.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position, el[0].color = 0.42, (0.22, 0.22, 0.24, 1); el[1].position, el[1].color = 0.62, (0.75, 0.74, 0.72, 1)
    l.new(tc.outputs["Object"], nz.inputs["Vector"]); l.new(nz.outputs["Fac"], cr.inputs[0]); l.new(cr.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    if estr:
        l.new(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = estr
    return m

def orbit(o, center, r, a0, a1, f0, f1, plane="xz", steps=24):
    """Objekt auf Kreisbahn von Winkel a0 nach a1 (Grad)"""
    keys = []
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        off = Vector((math.cos(a) * r, 0, math.sin(a) * r)) if plane == "xz" else Vector((math.cos(a) * r, math.sin(a) * r, 0))
        keys.append((round(f0 + (f1 - f0) * k / steps), Vector(center) + off))
    move(o, keys, linear=True)

M_PERSON = mat("Person", (0.75, 0.75, 0.78), rough=0.5)
M_SKYMOON = moon_mat("SkyMoon", estr=0.9, scale=4.0)

# --- 1: Tageshimmel mit Mond, Person staunt ---
o = SLOT(1); ground(o); head = person(o, M_PERSON)
mo = sphere(o + Vector((-7, 40, 16)), 2.2, M_SKYMOON, seg=64); pop(mo, F(1, 0.0), F(1, 0.3)); wobble(mo, 0.4)
camera(1, o + Vector((0.8, -4.6, 0.9)), o + Vector((-2.0, 30, 11)), lens=24, loc_end=o + Vector((0.2, -3.6, 0.7)))

# --- 2: Sonne und Mond laufen beide einen Bogen über den Horizont ---
o = SLOT(2); floor(o, z=-1.5)
hz, _ = bar(o + Vector((-3.2, 0, -1.45)), o + Vector((3.2, 0, -1.45)), 0.035, emis("Horizon", (0.4, 0.8, 0.3), 1.5))
arc_c, R = o + Vector((0, 0, -1.45)), 2.7
for k in range(25):
    a = math.radians(k * 7.5); p = arc_c + Vector((math.cos(a) * R, 0.15, math.sin(a) * R))
    d = sphere(p, 0.035, emis(f"dot{k}", (0.6, 0.65, 0.8), 1.5), seg=10)
sun2 = sphere(arc_c + Vector((R, 0, 0)), 0.38, emis("Sun2", (1.0, 0.75, 0.2), 3.0), seg=32)
orbit(sun2, arc_c, R, 10, 170, F(2, 0.0), F(2, DURS[1]))
moon2 = sphere(arc_c + Vector((R, -0.2, 0)), 0.3, moon_mat("Moon2", estr=0.25), seg=48)
orbit(moon2, arc_c + Vector((0, -0.2, 0)), R, -10, 110, F(2, 0.0), F(2, DURS[1]))
area(o + Vector((0, -5, 4)), 300, 6)
camera(2, o + Vector((0, -10.0, 0.4)), o + Vector((0, 0, 0.1)), lens=36, loc_end=o + Vector((0, -9.2, 0.6)))

# --- 3: Mond umkreist die Erde ---
o = SLOT(3); e3 = earth(o, r=1.1); spin(e3, 2, 120, RANGES[3][0], RANGES[3][1])
bpy.ops.mesh.primitive_torus_add(major_radius=2.5, minor_radius=0.015, location=o, rotation=(math.radians(90), 0, 0))
ring = bpy.context.object; ring.data.materials.append(emis("Ring", (0.5, 0.6, 0.9), 1.2)); pop(ring, F(3, 0.0), F(3, 0.3))
m3 = sphere(o + Vector((2.5, 0, 0)), 0.32, moon_mat("Moon3"), seg=48)
orbit(m3, o, 2.5, -90, 300, F(3, 0.0), F(3, DURS[2]), steps=48)
camera(3, o + Vector((0.5, -10.5, 1.4)), o, lens=36, loc_end=o + Vector((-0.5, -9.6, 0.8)))

# --- 4: Vollmond: Sonne | Erde | Mond in einer Linie ---
def sun_earth(o):
    sun = sphere(o + Vector((4.6, 1.0, 0.4)), 1.4, emis("SunBig", (1.0, 0.7, 0.15), 3.0), seg=48)
    pop(sun, F(SCN_ID, 0.0), F(SCN_ID, 0.3))
    e = earth(o + Vector((0.3, 0, 0)), r=0.8); spin(e, 2, 40, RANGES[SCN_ID][0], RANGES[SCN_ID][1])
    for k in range(5):
        b, full = bar(o + Vector((3.1, 0.3, 1.2 - k * 0.6)), o + Vector((1.4, 0.0, 1.2 - k * 0.6)), 0.025, emis(f"ray{SCN_ID}{k}", (1, .8, .3), 2.0))
        grow(b, full, F(SCN_ID, 0.2 + k * 0.08), F(SCN_ID, 0.9 + k * 0.08))
SCN_ID = 4; o = SLOT(4); sun_earth(o)
m4 = sphere(o + Vector((-2.6, 0, 0.0)), 0.36, moon_mat("Moon4", estr=0.15), seg=48)
move(m4, [(F(4, 0.0), o + Vector((-2.6, 0, 1.6))), (F(4, 1.4), o + Vector((-2.4, 0, 0.0)))])
camera(4, o + Vector((0.4, -12.0, 0.6)), o + Vector((0.2, 0, 0.0)), lens=34, loc_end=o + Vector((-0.2, -11.2, 0.4)))

# --- 5: Halbmond: Mond steht quer zur Sonne ---
SCN_ID = 5; o = SLOT(5); sun_earth(o)
m5 = sphere(o + Vector((-2.4, 0, 0.0)), 0.36, moon_mat("Moon5", estr=0.15), seg=48)
orbit(m5, o + Vector((0.3, 0, 0)), 2.6, 180, 90, F(5, 0.0), F(5, 1.6))
bm, full = bar(o + Vector((0.3, -0.1, 0)), o + Vector((0.3, -0.1, 2.2)), 0.02, emis("Line90", (0.9, 0.9, 1.0), 1.5))
grow(bm, full, F(5, 1.6), F(5, 2.0))
camera(5, o + Vector((0.4, -12.0, 0.9)), o + Vector((0.2, 0, 0.5)), lens=34, loc_end=o + Vector((-0.2, -11.0, 0.7)))

# --- 6: Mond ist hell genug, Sterne verblassen ---
o = SLOT(6); ground(o); head = person(o, M_PERSON)
mo6 = sphere(o + Vector((-4, 40, 17)), 2.4, M_SKYMOON, seg=64); pop(mo6, F(6, 0.0), F(6, 0.3))
for k in range(14):
    p = o + Vector((rng.uniform(-14, 10), 40, rng.uniform(9, 27)))
    if (p - (o + Vector((-4, 40, 17)))).length < 4: continue
    m = emis(f"star{k}", (1, 1, 0.9), 6)
    st = sphere(p, 0.22, m, seg=12); pop(st, F(6, 0.2 + k * 0.05), F(6, 0.5 + k * 0.05))
    st.keyframe_insert("scale", frame=F(6, 4.6)); st.scale = (0.0001,) * 3; st.keyframe_insert("scale", frame=F(6, 6.0 + k * 0.03))
camera(6, o + Vector((0.6, -4.2, 0.9)), o + Vector((-2.0, 30, 13)), lens=22, loc_end=o + Vector((-0.2, -3.4, 0.8)))

# --- 7: Mond-Nahaufnahme neben Asphaltplatte ---
o = SLOT(7); floor(o, z=-1.2)
m7 = sphere(o + Vector((-0.7, 0, 1.1)), 1.25, moon_mat("Moon7", scale=5.0), seg=96); spin(m7, 2, 60, RANGES[7][0], RANGES[7][1])
pop(m7, F(7, 0.0), F(7, 0.3))
asph = mat("Asphalt", (0.09, 0.09, 0.1), rough=0.95)
sl = box(o + Vector((0.9, 0, -1.2)), (2.6, 2.0, 0.35), asph); grow(sl, 0.35, F(7, 2.4), F(7, 3.0))
for k in range(30):
    g = sphere(o + Vector((0.9 + rng.uniform(-1.2, 1.2), rng.uniform(-0.9, 0.9), -0.85)), 0.05, mat(f"grit{k}", (0.25, 0.25, 0.26), rough=0.9), seg=8)
    pop(g, F(7, 2.9), F(7, 3.1))
area(o + Vector((4, -4, 4)), 600, 5)
camera(7, o + Vector((0, -10.0, 1.6)), o + Vector((0, 0, 0.2)), lens=36, loc_end=o + Vector((0.6, -9.4, 0.9)))

# --- 8: Person schaut hoch zum Tagmond ---
o = SLOT(8); ground(o); head = person(o, M_PERSON)
mo8 = sphere(o + Vector((-2, 40, 25)), 2.2, M_SKYMOON, seg=64); pop(mo8, F(8, 0.0), F(8, 0.3)); wobble(mo8, 0.4)
camera(8, o + Vector((-1.6, -3.2, 0.5)), o + Vector((1.5, 30, 12)), lens=22, loc_end=o + Vector((-0.6, -2.6, 0.4)))

run()
