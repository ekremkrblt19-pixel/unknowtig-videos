# Bibliothek für die 3D-Szenen der unknowtig-Videos (Blender 5.3, Cycles).
# Wird von einem Szenen-Skript per exec() geladen. Erwartet vorher definiert:
#   DURS = [Szenenlängen in Sekunden, inkl. aller Szenen außer dem festen Outro]
# Umgebungsvariablen: RX, RY, SAMPLES, MODE (test|anim), OUT, GPU (1|0), TF (Testframes), FRAMES, NAME
import bpy, math, os, random
from mathutils import Vector, Matrix

ENV = os.environ
RX, RY = int(ENV.get("RX", "720")), int(ENV.get("RY", "1280"))
SAMPLES = int(ENV.get("SAMPLES", "16"))
MODE = ENV.get("MODE", "test")
OUT = ENV.get("OUT", ".")
GPU = ENV.get("GPU", "1") == "1"
FPS = 30
STARTS = [sum(DURS[:i]) for i in range(len(DURS))]
RANGES = {i + 1: (round(s * FPS) + 1, round((s + d) * FPS)) for i, (s, d) in enumerate(zip(STARTS, DURS))}
LAST = RANGES[len(DURS)][1]
rng = random.Random(5)

def F(scene, sec):
    """Szenen-Sekunde -> absoluter Frame"""
    return RANGES[scene][0] + round(sec * FPS)

def SLOT(i):
    """Jede Szene steht an einem eigenen, weit entfernten Ort"""
    return Vector((i * 1500.0, 0, 0))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
if GPU:
    cp = bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type = 'OPTIX'; cp.get_devices()
    for d in cp.devices: d.use = (d.type == 'OPTIX')
    sc.cycles.device = 'GPU'; sc.cycles.denoiser = 'OPTIX'
else:
    sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, LAST
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

# ---------------- Materialien ----------------
def mat(name, color=(0.8, 0.8, 0.8), rough=0.4, metal=0.0, emit=None, estr=0.0, glass=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if glass:
        b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.5
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    return m

def emis(name, color, strength):
    """Leuchtmaterial. Stärke 1-3 hält die Farbe satt (höher = wird weiß)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m

def key_strength(m, pairs):
    e = m.node_tree.nodes.get("Emission")
    sock = e.inputs["Strength"] if e else m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in pairs:
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)

# Farbpalette (passt zu den Overlays)
C_BLUE, C_RED, C_YEL, C_VIO, C_ORANGE, C_GREEN = (0.03, 0.35, 1.0), (1.0, 0.05, 0.05), (1.0, 0.75, 0.1), (0.45, 0.15, 1.0), (1.0, 0.35, 0.03), (0.1, 0.8, 0.2)

# ---------------- Objekte ----------------
def sphere(loc, r, m, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=max(8, seg // 2))
    o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

def box(loc, size, m, bevel=0.05):
    """Quader, Ursprung unten mittig (wächst nach oben über scale.z)"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.data.transform(Matrix.Translation((0, 0, 0.5)))
    o.scale = size
    if bevel:
        bv = o.modifiers.new("b", 'BEVEL'); bv.width = bevel; bv.segments = 4
    o.data.materials.append(m); return o

def bar(p0, p1, r, m, verts=24):
    """Zylinder von p0 nach p1, Ursprung bei p0; gibt (objekt, volle_skalierung_z) zurück"""
    p0, p1 = Vector(p0), Vector(p1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=2, location=(0, 0, 0))
    o = bpy.context.object; o.data.transform(Matrix.Translation((0, 0, 1)))
    d = p1 - p0
    o.location = p0; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.scale = (1, 1, d.length / 2)
    bpy.ops.object.shade_smooth(); o.data.materials.append(m)
    return o, d.length / 2

def arrow(p0, p1, r, m, head=0.3):
    """Pfeil von p0 nach p1 (Schaft + Kegel). Gibt (schaft, full, kegel) zurück."""
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized()
    shaft, full = bar(p0, p1 - d * head * 0.8, r, m, verts=12)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=r * 3.2, depth=head, location=p1 - d * head / 2)
    cone = bpy.context.object; cone.rotation_mode = 'QUATERNION'
    cone.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); cone.data.materials.append(m)
    return shaft, full, cone

def wave(name, origin, amp, wl, length, r, m):
    """Sinuswelle als Röhre entlang x (Ursprung am linken Ende)"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6
    sp = cu.splines.new('POLY'); n = int(length / 0.04); sp.points.add(n - 1)
    for i in range(n):
        x = i * 0.04; sp.points[i].co = (x, 0, amp * math.sin(x / wl * 2 * math.pi), 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.location = origin
    cu.materials.append(m); return o

def person(loc, m):
    """Einfache Figur (1,85 groß). Gibt die Kopfposition zurück."""
    x, y, z = loc
    for p0, p1, r in (((x - 0.12, y, z), (x - 0.1, y, z + 0.85), 0.07), ((x + 0.12, y, z), (x + 0.1, y, z + 0.85), 0.07),
                      ((x, y, z + 0.8), (x, y, z + 1.45), 0.15),
                      ((x - 0.18, y, z + 1.4), (x - 0.42, y, z + 0.8), 0.055), ((x + 0.18, y, z + 1.4), (x + 0.42, y, z + 0.8), 0.055)):
        bar(p0, p1, r, m, verts=16)
    sphere((x, y, z + 1.68), 0.17, m, seg=24)
    return Vector((x, y, z + 1.68))

def text3d(body, loc, size, m, extrude=0.03):
    """3D-Schrift (sparsam einsetzen, Beschriftungen besser als Overlay)"""
    bpy.ops.object.text_add(location=loc, rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.data.body = body; o.data.size = size; o.data.extrude = extrude
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.materials.append(m); return o

# ---------------- Animation ----------------
def grow(o, full, f0, f1, axis=2):
    s = list(o.scale); s[axis] = 0.0001; o.scale = s; o.keyframe_insert("scale", frame=f0)
    s[axis] = full; o.scale = s; o.keyframe_insert("scale", frame=f1)

def pop(o, f0, f1, s=1.0):
    o.scale = (0.0001,) * 3; o.keyframe_insert("scale", frame=f0)
    o.scale = (s,) * 3; o.keyframe_insert("scale", frame=f1)

def hide_after(o, f):
    """Objekt ab Frame f unsichtbar (z. B. wenn ein Ort von 2 Szenen genutzt wird)"""
    s = tuple(o.scale); o.keyframe_insert("scale", frame=f); o.scale = (0.0001,) * 3; o.keyframe_insert("scale", frame=f + 1); o.scale = s

def move(o, keys, linear=False):
    """keys = [(frame, (x,y,z)), ...]"""
    for f, p in keys:
        o.location = p; o.keyframe_insert("location", frame=f)
    if linear:
        for fc in all_fcurves(o):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def wobble(o, strength=0.2, scale=25):
    """sanftes Schweben (Noise auf der Position)"""
    o.keyframe_insert("location", frame=1)
    for fc in all_fcurves(o):
        if fc.data_path == "location":
            nm = fc.modifiers.new('NOISE'); nm.scale = scale; nm.strength = strength; nm.phase = rng.uniform(0, 100)

def spin(o, axis, deg, f0, f1):
    r = list(o.rotation_euler); o.keyframe_insert("rotation_euler", frame=f0)
    r[axis] += math.radians(deg); o.rotation_euler = r; o.keyframe_insert("rotation_euler", frame=f1)

def particles_burst(center, n, color, f0, life=30, dist=1.8, r=0.06, strength=6, name="burst"):
    """kleine Leuchtpunkte fliegen ab Frame f0 in alle Richtungen"""
    m = emis(name, color, strength)
    for j in range(n):
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        b = sphere(center, r, m, seg=12)
        for f, loc, s in ((1, center, 0.0001), (f0, center, 0.0001), (f0 + 1, center, 1), (f0 + life, Vector(center) + d * dist, 0.0001)):
            b.location = loc; b.scale = (s,) * 3; b.keyframe_insert("location", frame=f); b.keyframe_insert("scale", frame=f)

def all_fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action: return []
    try:
        return list(ad.action.fcurves)
    except AttributeError:
        out = []
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags: out += list(bag.fcurves)
        return out

# ---------------- Kamera & Licht ----------------
def camera(scene_id, loc, target, lens=35, loc_end=None):
    """Kamera für eine Szene; optional sanfte Fahrt bis loc_end. Bindet sie an die Szene."""
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.name = f"Cam{scene_id}"
    c.data.lens = lens
    bpy.ops.object.empty_add(location=target); t = bpy.context.object
    k = c.constraints.new('TRACK_TO'); k.target = t; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    if loc_end is not None:
        c.keyframe_insert("location", frame=RANGES[scene_id][0])
        c.location = loc_end; c.keyframe_insert("location", frame=RANGES[scene_id][1])
    mk = sc.timeline_markers.new(f"S{scene_id}", frame=RANGES[scene_id][0]); mk.camera = c
    return c, t

def area(loc, energy, size=6, color=(1, 1, 1), target=None):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = color
    k = l.constraints.new('TRACK_TO')
    bpy.ops.object.empty_add(location=target if target is not None else (loc[0], 0, 0)); t = bpy.context.object
    k.target = t; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    return l

def floor(origin, color=(0.02, 0.03, 0.06), rough=0.15, z=-1.7, size=60):
    bpy.ops.mesh.primitive_plane_add(size=size, location=Vector(origin) + Vector((0, 0, z)))
    o = bpy.context.object; o.data.materials.append(mat("Floor", color, rough=rough)); return o

def backdrop(origin, color=(0.02, 0.03, 0.07), y=1.5):
    bpy.ops.mesh.primitive_plane_add(size=60, location=Vector(origin) + Vector((0, y, 0)), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.data.materials.append(mat("Back", color, rough=0.6)); return o

# ---------------- Welt: dunkler Raum / echter Himmel / Sonne ----------------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
_wn, _wl = w.node_tree.nodes, w.node_tree.links; _wn.clear()
_out = _wn.new("ShaderNodeOutputWorld"); _mix = _wn.new("ShaderNodeMixShader")
_bg = _wn.new("ShaderNodeBackground")
_vor = _wn.new("ShaderNodeTexVoronoi"); _vor.inputs["Scale"].default_value = 300
_ramp = _wn.new("ShaderNodeValToRGB")
_ramp.color_ramp.elements[0].position = 0.0; _ramp.color_ramp.elements[0].color = (0.7, 0.75, 0.9, 1)
_ramp.color_ramp.elements[1].position = 0.03; _ramp.color_ramp.elements[1].color = (0.004, 0.007, 0.022, 1)
_wl.new(_vor.outputs["Distance"], _ramp.inputs[0]); _wl.new(_ramp.outputs[0], _bg.inputs[0])
SKY = _wn.new("ShaderNodeTexSky"); SKY.sky_type = 'MULTIPLE_SCATTERING'; SKY.sun_rotation = math.radians(90)
_sbg = _wn.new("ShaderNodeBackground"); _sbg.inputs["Strength"].default_value = 0.1
_wl.new(SKY.outputs[0], _sbg.inputs[0])
_wl.new(_bg.outputs[0], _mix.inputs[1]); _wl.new(_sbg.outputs[0], _mix.inputs[2]); _wl.new(_mix.outputs[0], _out.inputs[0])

SUN_DIR = Vector((1.0, 0.35, 0.25)).normalized()
bpy.ops.object.light_add(type='SUN'); SUN = bpy.context.object
SUN.rotation_euler = SUN_DIR.to_track_quat('Z', 'Y').to_euler(); SUN.data.angle = 0.05; SUN.data.energy = 2.0

def use_sky(scene_ids, elevations=None):
    """Szenen mit echtem Himmel (draußen). elevations = [(frame, grad), ...] für den Sonnenstand.
    Sonne steht bei +x. In Himmel-Szenen wird die Sonnenlampe ausgeschaltet."""
    fac = _mix.inputs[0]
    for sid in sorted(RANGES):
        v = 1.0 if sid in scene_ids else 0.0
        fac.default_value = v; fac.keyframe_insert("default_value", frame=RANGES[sid][0])
        SUN.data.energy = 0.0 if sid in scene_ids else 2.0; SUN.data.keyframe_insert("energy", frame=RANGES[sid][0])
    for f, el in (elevations or [(1, 40)]):
        SKY.sun_elevation = math.radians(el); SKY.keyframe_insert("sun_elevation", frame=f)
    for idb in (w.node_tree, SUN.data):
        for fc in all_fcurves(idb):
            if "sun_elevation" in fc.data_path: continue
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def ground(origin, color=(0.035, 0.07, 0.03), size=400):
    bpy.ops.mesh.primitive_plane_add(size=size, location=origin)
    o = bpy.context.object; o.data.materials.append(mat("Grass", color, rough=0.9)); return o

def earth(origin, r=1.5):
    """Erde mit Wolken und leuchtender Atmosphäre (Sonne bei SUN_DIR)"""
    o0 = Vector(origin)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=r, location=o0)
    e = bpy.context.object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("Earth"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 1.6; noise.inputs["Detail"].default_value = 10
    cr = n.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position, el[0].color = 0.50, (0.01, 0.04, 0.16, 1); el[1].position, el[1].color = 0.53, (0.06, 0.18, 0.05, 1)
    el.new(0.62).color = (0.25, 0.2, 0.08, 1)
    cl = n.new("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 3.5
    clr = n.new("ShaderNodeValToRGB"); c = clr.color_ramp.elements
    c[0].position, c[0].color = 0.55, (0, 0, 0, 1); c[1].position, c[1].color = 0.72, (1, 1, 1, 1)
    mx = n.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    l.new(tc.outputs["Object"], noise.inputs["Vector"]); l.new(tc.outputs["Object"], cl.inputs["Vector"])
    l.new(noise.outputs["Fac"], cr.inputs[0]); l.new(cl.outputs["Fac"], clr.inputs[0])
    l.new(clr.outputs[0], mx.inputs["Factor"]); l.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (0.9, 0.92, 0.95, 1)
    l.new(mx.outputs[2], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.55
    e.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=r * 1.047, location=o0)
    atm = bpy.context.object; bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("Atmo"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    o = n.new("ShaderNodeOutputMaterial"); geo = n.new("ShaderNodeNewGeometry")
    ndi = n.new("ShaderNodeVectorMath"); ndi.operation = 'DOT_PRODUCT'
    l.new(geo.outputs["Normal"], ndi.inputs[0]); l.new(geo.outputs["Incoming"], ndi.inputs[1])
    ab = n.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; l.new(ndi.outputs["Value"], ab.inputs[0])
    inv = n.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; l.new(ab.outputs[0], inv.inputs[1])
    pos = n.new("ShaderNodeVectorMath"); pos.operation = 'SUBTRACT'; pos.inputs[1].default_value = o0
    l.new(geo.outputs["Position"], pos.inputs[0])
    nrm = n.new("ShaderNodeVectorMath"); nrm.operation = 'NORMALIZE'; l.new(pos.outputs[0], nrm.inputs[0])
    dot = n.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = SUN_DIR
    l.new(nrm.outputs[0], dot.inputs[0])
    col = n.new("ShaderNodeValToRGB"); ce = col.color_ramp.elements
    ce[0].position, ce[0].color = 0.42, (0, 0, 0, 1); ce[1].position, ce[1].color = 0.72, (0.2, 0.5, 1.0, 1)
    ce.new(0.53).color = (1.0, 0.4, 0.08, 1); ce.new(0.48).color = (0.6, 0.08, 0.04, 1)
    mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    l.new(dot.outputs["Value"], mr.inputs[0]); l.new(mr.outputs[0], col.inputs[0])
    pw = n.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 4.0; l.new(inv.outputs[0], pw.inputs[0])
    em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 3.5; l.new(col.outputs[0], em.inputs["Color"])
    tr = n.new("ShaderNodeBsdfTransparent"); ms = n.new("ShaderNodeMixShader")
    l.new(pw.outputs[0], ms.inputs[0]); l.new(tr.outputs[0], ms.inputs[1]); l.new(em.outputs[0], ms.inputs[2])
    l.new(ms.outputs[0], o.inputs[0]); atm.data.materials.append(m)
    atm.visible_diffuse = False; atm.visible_glossy = False; atm.visible_shadow = False
    return e

# ---------------- Ausgabe ----------------
def run():
    """Am Ende des Szenen-Skripts aufrufen."""
    if MODE == "test":
        for f in [int(x) for x in ENV.get("TF", "45").split()]:
            sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"t_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        if ENV.get("FRAMES"):
            sc.frame_start, sc.frame_end = map(int, ENV["FRAMES"].split("-"))
        st = sc.render.image_settings
        st.media_type = 'VIDEO'; st.file_format = 'FFMPEG'
        sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
        sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
        sc.render.filepath = os.path.join(OUT, ENV.get("NAME", "render_"))
        bpy.ops.render.render(animation=True)
