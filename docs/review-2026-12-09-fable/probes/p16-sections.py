# Exact cross-sections: (1) the knee web section in the fork gap's mid plane (B at 6, F at 7), (2) the servo bar's
# section through a pivot pilot, (3) the horn's thinnest walls, (4) body material behind a rail tab screw,
# (5) abdomen: gap to the body, lid fit, rail play.
import FreeCAD, Part, math, json
from FreeCAD import Vector as V
R = "/tmp/fable-review/"
def rd(k): return Part.read(R + "brep/" + k + ".brep")
print("## 1. knee web section at the gap mid-plane (common with a thin slab, volume / thickness)")
for part in "BF":
    for tag, c in (("EndLegs", 15.0), ("MidLegs", 30.0)):
        s = rd(f"L__{part}_{tag}_Shape")
        for yy, lab in ((c, "mid-gap"), (c - 2.0, "0.3 inside the gap from the inner cheek"), (c + 2.0, "0.3 inside the gap from the outer cheek")):
            slab = Part.makeBox(30, 0.02, 30, V(-15, yy - 0.01, -15))
            try:
                cm = s.common(slab); a = cm.Volume / 0.02
                bb = cm.BoundBox; print(f"   {part}_{tag} {lab} (y {yy}): section area {a:.2f} mm2 in {len(cm.Solids)} piece(s); x {bb.XMin:.2f}..{bb.XMax:.2f} z {bb.ZMin:.2f}..{bb.ZMax:.2f}")
            except Exception as e: print("   ", part, tag, lab, "boolean failed:", str(e)[:80])
print("## 2. servo bar: section at x = 8.625 (through a pilot) and at x = 12 (clear of it)")
bar = rd("C__ServoBar_B")
for x in (8.625, 12.0):
    sl = bar.slice(V(1, 0, 0), x)
    for w in sl:
        pts = sorted(set((round(v.Y, 3), round(v.Z, 3)) for v in w.Vertexes)); print(f"   x {x}: wire vertices (y, z): {pts}")
pil = Part.makeCylinder(1.1, 20, V(8.625, 40, 38.5), V(0, 1, 0))
print("   pilot axis z 38.5 r 1.1: rail bottom z 35.7 -> wall under the pilot %.3f; chamfered at the outer face to z 36.2 -> %.3f; above %.3f (1.2 fillet at the outer top edge: %.3f)" % (38.5 - 1.1 - 35.7, 38.5 - 1.1 - 36.2, 42.5 - 38.5 - 1.1, 41.3 - 38.5 - 1.1))
for nm in ("A__ServoB1", "A__ServoB2", "A__ServoB3", "A__ServoB4", "A__HalfB", "A__HalfA_placed", "A__Dome", "A__ServoBar_A"):
    o = rd(nm); c = bar.common(o); print(f"   ServoBar_B vs {nm[3:]}: common {c.Volume:.4f} mm3, dist {bar.distToShape(o)[0]:.4f}")
print("## 3. horn")
h = rd("L__E_Horn")
print("   volume %.2f; socket-to-hex-corner wall: 6.5 - 2.5 - 5.0/sqrt(3) = %.3f; hub wall 4.18 - 2.5 = %.2f; boss wall 3.0 - 1.4 = %.2f" % (h.Volume, 6.5 - 2.5 - 5.0 / math.sqrt(3), 4.18 - 2.5, 3.0 - 1.4))
sl = h.slice(V(0, 1, 0), 1.0)
for w in sl: print("   section y 1.0: wire length %.2f, bbox x %.2f..%.2f z %.2f..%.2f, closed %s" % (w.Length, w.BoundBox.XMin, w.BoundBox.XMax, w.BoundBox.ZMin, w.BoundBox.ZMax, w.isClosed()))
# exact min distance between the socket wall and the hex pocket faces
cyl = [f for f in h.Faces if f.Surface.__class__.__name__ == "Cylinder" and abs(f.Surface.Radius - 2.5) < 1e-6][0]
hexf = [f for f in h.Faces if f.Surface.__class__.__name__ == "Plane" and abs(f.Surface.Axis.y) < 1e-6 and f.BoundBox.YMax < 2.01 and f.BoundBox.XMin > 3]
print("   hex pocket faces: %d; nearest to the socket bore: %.3f mm" % (len(hexf), min(cyl.distToShape(f)[0] for f in hexf)))
srv = rd("A__ServoB1"); hp = rd("A__Leg1_B_E"); c = hp.common(srv); print("   Leg1_B_E vs ServoB1 (as saved): common %.4f mm3, dist %.4f" % (c.Volume, hp.distToShape(srv)[0]))
print("## 4. body material behind the rail-tab screws (r 1.0 x 12 probe from the wall inward at z 27)")
for nm, y0, sgn in (("A__HalfB", 45.5, -1), ("A__HalfA_placed", 0.0, 1)):
    half = rd(nm)
    for x in (21.125, 46.125, 71.125):
        pr = Part.makeCylinder(1.0, 12, V(x, y0, 27.0), V(0, sgn, 0)); c = half.common(pr)
        print(f"   {nm[3:]} x {x}: solid fraction {c.Volume / pr.Volume:.3f} of a 12 mm deep probe")
print("## 5. ABDOMEN: gaps")
bowl = rd("A__Abdomen_Bowl"); lid = rd("A__Abdomen_Lid"); hg = rd("A__Abdomen_Hourglass")
for nm in ("A__HalfB", "A__HalfA_placed"):
    o = rd(nm); c = bowl.common(o); print(f"   bowl vs {nm[3:]}: common {c.Volume:.4f}, dist {bowl.distToShape(o)[0]:.4f}")
c = bowl.common(lid); print(f"   bowl vs lid: common {c.Volume:.4f}, dist {bowl.distToShape(lid)[0]:.4f}")
c = bowl.common(hg); print(f"   bowl vs hourglass: common {c.Volume:.4f}, dist {bowl.distToShape(hg)[0]:.4f}")
for nm in ("A__ServoBar_A", "A__ServoBar_B", "A__ServoA1", "A__ServoB1", "A__Dome"):
    o = rd(nm); print(f"   bowl vs {nm[3:]}: dist {bowl.distToShape(o)[0]:.4f}")
print("DONE")
