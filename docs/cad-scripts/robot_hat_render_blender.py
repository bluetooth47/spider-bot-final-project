# Whole robot with the mock-up 46 hat, Blender headless. Writes renders/2026-12-09-robot-hat-<view>.png
import os, sys, math, glob, json
import bpy
from mathutils import Vector
STL = "/tmp/robotrender/stl"; OUT = "/home/null/Projects/spider-bot/renders"
COLS = json.load(open("/tmp/robotrender/colors.json"))
def lin(c): return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
    try: sc.render.engine = eng; break
    except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.film_transparent = False
try: sc.view_settings.view_transform = "Standard"
except Exception: pass
try: sc.eevee.taa_render_samples = 48
except Exception: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes["Background"]; bgn.inputs["Strength"].default_value = 1.0
LIGHTS = []
for nm, rot, en, col in (("key", (50, 0, 125), 3.0, (1.0, 0.95, 1.0)), ("fill", (65, 0, -40), 1.0, (0.75, 0.7, 1.0)),
                         ("rim", (110, 0, 200), 3.0, (0.55, 1.0, 0.35)), ("under", (170, 0, 90), 0.4, (1, 1, 1))):
    ld = bpy.data.lights.new(nm, "SUN"); ld.energy = en; ld.color = col
    lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo); lo.rotation_euler = [math.radians(a) for a in rot]; LIGHTS.append(lo)
mats = {}
def mat(c):
    k = tuple(c)
    if k not in mats:
        m = bpy.data.materials.new(str(k)); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(c); b.inputs["Roughness"].default_value = 0.45
        mats[k] = m
    return mats[k]
objs = {}
for p in sorted(glob.glob(STL + "/*.stl")):
    nm = os.path.basename(p)[:-4]
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=p, forward_axis="Y", up_axis="Z")
    o = [x for x in bpy.data.objects if x not in before][0]
    o.data.materials.clear(); o.data.materials.append(mat(COLS[nm])); objs[nm] = o
EYE = (1.0, 0.12, 0.2)
em = bpy.data.materials.new("eyes"); em.use_nodes = True
eb = em.node_tree.nodes["Principled BSDF"]; eb.inputs["Base Color"].default_value = lin(EYE)
eb.inputs["Emission Color"].default_value = lin(EYE); eb.inputs["Emission Strength"].default_value = 3.0
led = objs["Ref_LEDs"]; led.data.materials.clear(); led.data.materials.append(em)
pts = [led.matrix_world @ Vector(v.co) for v in led.data.vertices]
EYES = []
for side in (lambda q: q.y < 22.75, lambda q: q.y >= 22.75):
    g = [q for q in pts if side(q)]
    c = sum(g, Vector()) / len(g)
    pl = bpy.data.lights.new("eyeglow", "POINT"); pl.energy = 450; pl.color = EYE; pl.shadow_soft_size = 1.5
    po = bpy.data.objects.new("eyeglow", pl); sc.collection.objects.link(po); po.location = c + Vector((6, 0, 0)); EYES.append(c)
print("eyes at", [tuple(round(x, 1) for x in c) for c in EYES])
# ground shadow catcher-ish plane
zmin = min(min((o.matrix_world @ Vector(v.co)).z for v in o.data.vertices) for o in objs.values())
bpy.ops.mesh.primitive_plane_add(size=40000, location=(45, 22.75, zmin - 0.2))
gp = bpy.context.active_object
cd = bpy.data.cameras.new("cam"); cd.clip_start, cd.clip_end = 1, 60000
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
def look(loc, tgt, lens=50, ortho=None):
    cam.location = Vector(loc); cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    else: cd.type = "PERSP"; cd.lens = lens
C = (45, 22.75, 20)
VIEWS = {
  "hero-dark":  dict(bg=(0.09, 0.09, 0.11), ground=(0.12, 0.12, 0.14), loc=(330, -250, 230), tgt=C, lens=45),
  "hero-light": dict(bg=(0.96, 0.96, 0.97), ground=(0.93, 0.93, 0.95), loc=(330, -250, 230), tgt=C, lens=45),
  "front-low":  dict(bg=(0.96, 0.96, 0.97), ground=(0.93, 0.93, 0.95), loc=(380, -120, 70), tgt=(50, 22.75, 25), lens=55),
  "face":       dict(bg=(0.09, 0.09, 0.11), ground=(0.12, 0.12, 0.14), loc=(250, -60, 110), tgt=(78, 22.75, 52), lens=70),
  "face-portrait": dict(bg=(0.09, 0.09, 0.11), ground=(0.12, 0.12, 0.14), loc=(260, -110, 120), tgt=(70, 22.75, 40), lens=50, res=(1008, 1080)),
  "hero-portrait": dict(bg=(0.09, 0.09, 0.11), ground=(0.12, 0.12, 0.14), loc=(300, -260, 210), tgt=(45, 22.75, 15), lens=62, res=(1068, 1080)),
  "side":       dict(bg=(0.96, 0.96, 0.97), ground=(0.93, 0.93, 0.95), loc=(45, -500, 40), tgt=(45, 22.75, 22), ortho=300),
  "top":        dict(bg=(0.96, 0.96, 0.97), ground=(0.93, 0.93, 0.95), loc=(45, 22.75, 500), tgt=(45, 22.75, 0), ortho=380),
}
views = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(VIEWS)
for v in views:
    d = VIEWS[v]
    bgn.inputs["Color"].default_value = lin(d["bg"])
    gp.data.materials.clear(); gp.data.materials.append(mat(d["ground"]))
    sc.render.resolution_x, sc.render.resolution_y = d.get("res", (1920, 1080))
    look(d["loc"], d["tgt"], d.get("lens", 50), d.get("ortho"))
    sc.render.filepath = os.path.join(OUT, "2026-12-09-robot-hat-%s.png" % v)
    bpy.ops.render.render(write_still=True); print("wrote", sc.render.filepath, flush=True)
    keep = {o.name: list(o.data.materials) for o in bpy.data.objects if o.type == "MESH"}
    blk = bpy.data.materials.get("blk") or bpy.data.materials.new("blk")
    blk.use_nodes = True; bb = blk.node_tree.nodes["Principled BSDF"]; bb.inputs["Base Color"].default_value = (0, 0, 0, 1); bb.inputs["Roughness"].default_value = 1.0; bb.inputs["Specular IOR Level"].default_value = 0.0
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name != led.name:
            o.data.materials.clear(); o.data.materials.append(blk)
    oldbg = tuple(bgn.inputs["Color"].default_value); bgn.inputs["Color"].default_value = (0, 0, 0, 1)
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.hide_render = True
    sc.render.filepath = os.path.join(OUT, "_glow-%s.png" % v)
    bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.hide_render = False
        if o.type == "MESH" and o.name in keep:
            o.data.materials.clear()
            for m in keep[o.name]: o.data.materials.append(m)
    bgn.inputs["Color"].default_value = oldbg
