# Section outlines near the thin spots found by p11 (HalfB servo pockets, dome rim, bowl front wall).
import FreeCAD as App, Part, json
R = "/tmp/fable-review/"
V = App.Vector
JOBS = [
 ("C__HalfB", (1,0,0), 8.7,  dict(y=(22,31), z=(0,12))),
 ("C__HalfB", (0,0,1), 4.6,  dict(x=(4,13.5), y=(22,31))),
 ("C__HalfB", (0,1,0), 25.4, dict(x=(4,13.5), z=(0,12))),
 ("C__Dome",  (0,1,0), 22.75, dict(x=(-3,9), z=(36,44))),
 ("C__Dome",  (1,0,0), 46.125, dict(y=(-3,9), z=(36,44))),
 ("C__Dome",  (0,0,1), 38.05, dict(x=(-3,9), y=(-3,9))),
 ("C__Abdomen_Bowl", (0,1,0), 8.5, dict(x=(-9,1), z=(0,7))),
 ("C__Abdomen_Bowl", (0,0,1), 0.6, dict(x=(-9,1), y=(0,18))),
 ("C__Abdomen_Bowl", (0,1,0), 22.75, dict(x=(-9,1), z=(0,7))),
 ("C__Abdomen_Lid", (0,1,0), 8.5, dict(x=(-9,-4), z=(0,6))),
]
def inwin(p, w):
    for k, (a, b) in w.items():
        v = getattr(p, k)
        if v < a - 1e-6 or v > b + 1e-6: return False
    return True
for key, n, d, w in JOBS:
    s = Part.Shape(); s.read(R + "brep/%s.brep" % key)
    wires = s.slice(V(*n), d)
    print("## %s cut by plane n=%s at %.3f: %d wires; outline points inside window %s" % (key, n, d, len(wires), w))
    for wi, wire in enumerate(wires):
        pts = []
        for e in wire.OrderedEdges:
            ty = e.Curve.__class__.__name__
            p0 = e.valueAt(e.FirstParameter); p1 = e.valueAt(e.LastParameter)
            if inwin(p0, w) or inwin(p1, w):
                extra = ""
                if ty == "Circle": extra = " r=%.3f c=(%.2f,%.2f,%.2f)" % (e.Curve.Radius, e.Curve.Center.x, e.Curve.Center.y, e.Curve.Center.z)
                pts.append("   %-8s (%.3f, %.3f, %.3f) -> (%.3f, %.3f, %.3f) len %.3f%s" % (ty[:8], p0.x, p0.y, p0.z, p1.x, p1.y, p1.z, e.Length, extra))
        if pts:
            print("  wire %d (closed %s, %d edges, length %.2f):" % (wi, wire.isClosed(), len(wire.Edges), wire.Length))
            for t in pts[:60]: print(t)
            if len(pts) > 60: print("   ... %d more" % (len(pts) - 60))
