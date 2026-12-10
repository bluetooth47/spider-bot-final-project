# Stage 2 (2026-12-09): the stepped-out F parts (docs/cad-scripts/f_pad.py) and the new horn E (horn.py).
# F: through stage_legs.py (legs file F + mirrors, 16 assembly F copies fitted as before).
# Horn: the 8 Leg*_E objects in the assembly keep their identity placement and get the new horn baked at the old horn's
# shaft (hub circle) and crank direction (boss circle); side A (inner face y -9.5, outward -y) is the side-B horn turned
# 180 deg about its crank axis (the horn is symmetric about its plane, so this equals the mirror image).
# The legs file gets a new object E_Horn (created by apply_stage.py: entry has "create": true), in the horn's own frame.
# Apply BEFORE 3-servobar-shift: that stage sets absolute placements (+1.25 x) on all 40 Leg* objects.
import FreeCAD as App, Part, json, math
V = App.Vector
LABEL = "2-fpad-horn"
NEW = {"F_EndLegs": "/tmp/spider-takeover/fp2/F_EndLegs_Shape.brep", "F_MidLegs": "/tmp/spider-takeover/fp2/F_MidLegs_Shape.brep"}
exec(open("/home/null/Projects/spider-bot/docs/handoff-2026-12-09/legfix-scripts/stage_legs.py").read())
exec(open("/home/null/Projects/spider-bot/docs/cad-scripts/horn.py").read())
H = build()
man = json.load(open(STAGE + "manifest.json"))
f = STAGE + "legs__E_Horn.brep"; H.exportBrep(f)
man.append(dict(doc="spoide_legs", obj="E_Horn", brep=f, placement=[[0, 0, 0], [0, 0, 0, 1]], sig=sig(H), create=True))
asm = App.openDocument(CAD + "spoide_assembly.FCStd")
for o in asm.Objects:
    if not (o.Name.startswith("Leg") and o.Name.endswith("_E")): continue
    assert o.Placement.isIdentity()
    hub = boss = None
    for e in o.Shape.Edges:
        try: c = e.Curve
        except Exception: continue
        if isinstance(c, Part.Circle):
            if abs(c.Radius - 4.18) < 0.01: hub = c.Center
            if abs(c.Radius - 2.5) < 0.01: boss = c.Center
    ux, uz = boss.x - hub.x, boss.z - hub.z; n = math.hypot(ux, uz); ux, uz = ux / n, uz / n
    side_b = o.Shape.BoundBox.YMin > 22.75
    if side_b: M = App.Matrix(ux, 0, -uz, hub.x, 0, 1, 0, 55.0, uz, 0, ux, hub.z, 0, 0, 0, 1)
    else:      M = App.Matrix(ux, 0, uz, hub.x, 0, -1, 0, -9.5, uz, 0, -ux, hub.z, 0, 0, 0, 1)
    s = H.copy(); s.transformShape(M, True); s.Placement = App.Placement()
    j4 = V(hub.x + 6.5 * ux, 0, hub.z + 6.5 * uz)
    f = STAGE + "asm__%s.brep" % o.Name; s.exportBrep(f)
    man.append(dict(doc="spoide_assembly", obj=o.Name, brep=f, placement=[[0, 0, 0], [0, 0, 0, 1]], sig=sig(s)))
    print("   %s: hub (%.3f, %.3f), crank %.1f deg, joint 4 lands %.4f from the old boss centre; y %.2f..%.2f" % (
        o.Name, hub.x, hub.z, math.degrees(math.atan2(uz, ux)), math.hypot(j4.x - boss.x, j4.z - boss.z), s.BoundBox.YMin, s.BoundBox.YMax), flush=True)
json.dump(man, open(STAGE + "manifest.json", "w"), indent=1)
print("   staged %d objects in %s" % (len(man), STAGE))
