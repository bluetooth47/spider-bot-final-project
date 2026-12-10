import FreeCAD as App, Part, json, os, hashlib, math
V = App.Vector
exec(open('/home/null/Projects/spider-bot/docs/cad-scripts/servo_bar.py').read())
B = build(); A = B.mirror(V(0, 22.75, 0), V(0, 1, 0))
print("   ServoBar_B: valid %s solids %d faces %d vol %.1f" % (B.isValid(), len(B.Solids), len(B.Faces), B.Volume))
# wall under each pilot: material between the rail bottom and the pilot, sampled across the rail's depth
for x in SX:
    ws = []
    for y in [WALL + 0.2 + i * (Y1 - WALL - 0.25) / 20 for i in range(21)]:
        zs = [35.0 + k * 0.01 for k in range(400)]
        inside = [z for z in zs if z < J2Z - 1.1 and B.isInside(V(x, y, z), 1e-7, True)]
        ws.append(len(inside) * 0.01)
    print("   pilot at x %.3f: wall under it %.2f (min, across the rail) .. %.2f; at the outer face %.2f" % (x, min(ws), max(ws), ws[-1]))
asm = App.openDocument("/home/null/Projects/spider-bot/cad/spoide_assembly.FCStd")
for n in ("ServoB1", "ServoB2", "ServoB3", "ServoB4", "HalfB", "HalfA_placed", "Dome"):
    s = asm.getObject(n).Shape; v = s.common(B).Volume + s.common(A).Volume
    print("   bar vs %s: overlap %.4f mm3, gap %.3f" % (n, v, min(s.distToShape(B)[0], s.distToShape(A)[0])))
# servo shaft axes: the outermost cylinder along y on each side-B servo
for n in ("ServoB1", "ServoB2", "ServoB3", "ServoB4"):
    s = asm.getObject(n).Shape; top = [f for f in s.Faces if f.BoundBox.YMin > 54.4]
    print("   %s faces beyond y 54.4: %s" % (n, [(type(f.Surface).__name__, round(f.BoundBox.Center.x, 3), round(f.BoundBox.Center.z, 3), round(f.BoundBox.XLength, 2), round(f.BoundBox.YMin, 2), round(f.BoundBox.YMax, 2)) for f in top]), flush=True)
STAGE = "/home/null/Projects/spider-bot/docs/handoff-2026-12-09/breps/stage/3-servobar-shift/"; os.makedirs(STAGE, exist_ok=True)
def sig(s): return hashlib.md5(repr(sorted((round(v.X, 3), round(v.Y, 3), round(v.Z, 3)) for v in s.Vertexes)).encode()).hexdigest()[:12]
man = []
for doc, obj, sh in (("spoide_center_body", "ServoBar_B_Shape", B), ("spoide_center_body", "ServoBar_A_Shape", A), ("spoide_assembly", "ServoBar_B", B), ("spoide_assembly", "ServoBar_A", A)):
    f = STAGE + "%s__%s.brep" % (doc, obj); sh.exportBrep(f); man.append(dict(doc=doc, obj=obj, brep=f, placement=[[0, 0, 0], [0, 0, 0, 1]], sig=sig(sh)))
legs = [o for o in asm.Objects if o.Name.startswith("Leg")]
for o in legs:
    p = o.Placement; man.append(dict(doc="spoide_assembly", obj=o.Name, placement=[[p.Base.x + 1.25, p.Base.y, p.Base.z], list(p.Rotation.Q)]))
json.dump(man, open(STAGE + "manifest.json", "w"), indent=1)
print("   staged: 4 bar shapes + %d leg placements (+1.25 x)" % len(legs))
# B's joint-2 hole after the shift vs the pilot, and the B face to the rail, on every leg copy
for o in legs:
    if o.Name[-2:] != "_B": continue
    s = o.Shape.copy(); s.translate(V(1.25, 0, 0))
    cs = []
    for e in s.Edges:
        try: c = e.Curve
        except Exception: continue
        if isinstance(c, Part.Circle) and abs(c.Radius - 2.05) < 0.01 and abs(c.Center.z - J2Z) < 0.5: cs.append(c.Center)
    bar = B if o.Name.split("_")[1] == "B" else A
    print("   %s joint-2 hole x %s, gap to rail %.3f" % (o.Name, sorted(set(round(c.x, 3) for c in cs)), s.distToShape(bar)[0]))
