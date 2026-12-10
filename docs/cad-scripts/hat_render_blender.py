"""Pictures of the real hat solids, part 2 (Blender, headless) from the STLs that hat_render.py writes to /tmp/hat/c/stl
and the two print STLs. Writes renders/hat-build-{iso,front,side,inside,exploded,base-top,print}.png (1920x1080).

Run (after hat_render.py):
  systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=6G -p CPUWeight=20 \
      blender -b --factory-startup --python /home/null/Projects/spider-bot/docs/cad-scripts/hat_render_blender.py [-- view ...]
"""
import os
import sys
import math
import glob

import bpy
from mathutils import Vector

PROJECT = "/home/null/Projects/spider-bot"
STL = "/tmp/hat/c/stl"
OUT = os.path.join(PROJECT, "renders")
COL = {"base": "#c7488a", "shell": "#ff5fae", "board": "#2f9e44", "camera": "#9a9aa2", "tail": "#d9b44a", "ribbon": "#e8c35a",
       "leds": "#e03131", "body": "#3d3d44", "bars": "#7d7d86", "servo": "#2a2a30", "legs": "#c8c8cc", "abdomen": "#4a4a52",
       "bed": "#26262c"}


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def material(name, hexcol, rough=0.55, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = srgb(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def imp(path, name, mat):
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=path, forward_axis="Y", up_axis="Z", global_scale=1.0)
    new = [o for o in bpy.data.objects if o not in before]
    o = new[0]
    o.name = name
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
        try:
            sc.render.engine = eng
            break
        except Exception:
            continue
    print("engine", sc.render.engine)
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    try:
        sc.view_settings.view_transform = "Standard"
    except Exception:
        pass
    if sc.render.engine == "CYCLES":
        sc.cycles.samples = 48
        sc.cycles.device = "CPU"
    else:
        try:
            sc.eevee.taa_render_samples = 32
        except Exception:
            pass
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = srgb("#17171c")
    bg.inputs["Strength"].default_value = 1.0
    for nm, rot, en in (("key", (math.radians(50), 0, math.radians(125)), 3.2), ("fill", (math.radians(65), 0, math.radians(-40)), 1.4),
                        ("rim", (math.radians(110), 0, math.radians(200)), 1.0), ("under", (math.radians(170), 0, math.radians(90)), 0.6)):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy = en
        try:
            ld.angle = math.radians(8)
        except Exception:
            pass
        lo = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(lo)
        lo.rotation_euler = rot
    cd = bpy.data.cameras.new("cam")
    cd.clip_start, cd.clip_end = 1.0, 5000.0
    co = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    return sc, co


def look(co, loc, target, ortho=None, lens=50):
    co.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho:
        co.data.type = "ORTHO"
        co.data.ortho_scale = ortho
    else:
        co.data.type = "PERSP"
        co.data.lens = lens


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    views = argv or ["iso", "front", "side", "inside", "exploded", "base-top", "print"]
    sc, cam = setup()
    M = {k: material(k, v, 0.5 if k not in ("camera", "bars") else 0.35, 0.3 if k == "camera" else 0.0) for k, v in COL.items()}
    O = {}
    O["base"] = imp(os.path.join(STL, "hat_base.stl"), "base", M["base"])
    O["shell"] = imp(os.path.join(STL, "hat_shell.stl"), "shell", M["shell"])
    O["board"] = imp(os.path.join(STL, "ref_board.stl"), "board", M["board"])
    O["camera"] = imp(os.path.join(STL, "ref_camera.stl"), "camera", M["camera"])
    O["tail"] = imp(os.path.join(STL, "ref_tail.stl"), "tail", M["tail"])
    O["ribbon"] = imp(os.path.join(STL, "ref_ribbon.stl"), "ribbon", M["ribbon"])
    O["leds"] = imp(os.path.join(STL, "ref_leds.stl"), "leds", M["leds"])
    robot = []
    for p in sorted(glob.glob(os.path.join(STL, "body_*.stl"))):
        robot.append(imp(p, os.path.basename(p)[:-4], M["body"]))
    for p in sorted(glob.glob(os.path.join(STL, "bar_*.stl"))):
        robot.append(imp(p, os.path.basename(p)[:-4], M["bars"]))
    for p in sorted(glob.glob(os.path.join(STL, "servo_*.stl"))):
        robot.append(imp(p, os.path.basename(p)[:-4], M["servo"]))
    for p in sorted(glob.glob(os.path.join(STL, "abdomen_*.stl"))):
        robot.append(imp(p, os.path.basename(p)[:-4], M["abdomen"]))
    for p in sorted(glob.glob(os.path.join(STL, "leg_*.stl"))):
        robot.append(imp(p, os.path.basename(p)[:-4], M["legs"]))
    O["pbase"] = imp(os.path.join(PROJECT, "print/hat_base.stl"), "print_base", M["base"])
    O["pshell"] = imp(os.path.join(PROJECT, "print/hat_shell.stl"), "print_shell", M["shell"])
    O["pshell"].location = (0, 62.0, 0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(77.5, 45.0, -0.05))
    bed = bpy.context.active_object
    bed.scale = (130, 150, 1)
    bed.data.materials.append(M["bed"])
    O["bed"] = bed
    hat = ["base", "shell", "board", "camera", "tail", "ribbon", "leds"]
    pl = bpy.data.lights.new("inner", "POINT")
    pl.energy = 1.2e4
    pl.shadow_soft_size = 3.0
    inner = bpy.data.objects.new("inner", pl)
    sc.collection.objects.link(inner)
    inner.location = (73, 22.75, 60)

    def show(names, with_robot):
        for k, o in O.items():
            o.hide_render = k not in names
        for o in robot:
            o.hide_render = not with_robot
            if with_robot == "no-near-legs" and o.name.startswith("leg_Leg") and "_A_" in o.name:
                o.hide_render = True
        inner.hide_render = True

    for v in views:
        O["shell"].location = (0, 0, 0)
        if v == "iso":
            show(hat, True)
            look(cam, (225, -170, 185), (64, 22.75, 30), lens=55)
        elif v == "front":
            show(hat, True)
            look(cam, (400, 22.75, 48), (0, 22.75, 48), ortho=150)
        elif v == "side":
            show(hat, "no-near-legs")          # side A legs hidden so the hat is not covered
            look(cam, (55, -400, 45), (55, 0, 45), ortho=175)
        elif v == "inside":
            show(["shell"], False)
            inner.hide_render = False
            look(cam, (52, 10, 18), (80, 22.75, 60), lens=24)
        elif v == "exploded":
            show(hat, True)
            O["shell"].location = (0, 0, 22)
            look(cam, (165, -85, 120), (77, 22.75, 58), lens=55)
        elif v == "base-top":
            show(["base", "board", "leds", "tail"], False)
            look(cam, (122, -22, 135), (77.5, 22.75, 44), lens=50)
        elif v == "print":
            show(["pbase", "pshell", "bed"], False)
            look(cam, (165, -70, 115), (77.5, 45, 6), lens=50)
        sc.render.filepath = os.path.join(OUT, "hat-build-%s.png" % v)
        bpy.ops.render.render(write_still=True)
        print("wrote", sc.render.filepath, flush=True)


main()
