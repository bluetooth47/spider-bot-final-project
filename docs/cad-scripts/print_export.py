# Print exports (2026-12-09, Juno's recommendation 7): every printed leg / rail / horn part as an STL, already lying on
# its bed face, into ~/Projects/spider-bot/print/. Headless (STL needs no colours). Abdomen and body halves untouched.
#   D (end, middle)            flat, a lap face down
#   G (end, middle, mirrors)   lap face down (the flat inner face; the dome up)
#   B, F (all 8)               pins vertical, outer face down (the joint 8 / 9 pad on the bed); use a brim and supports
#   servo bars A, B            wall face down
#   horn E                     inner face down (socket and nut pocket open to the bed)
# Leg parts are in leg coordinates (y = depth, inner = low y); the servo bars in body coordinates (side B wall at
# y 45.5 = low y, side A mirrored: wall at y 0 = high y). "low y down" is a +90 deg turn about x, "high y down" -90.
# Globals: SRC = {name: (brep path, "low" | "high")}, OUTDIR, DFL (linear deflection, default 0.03).
import FreeCAD as App, Part, MeshPart, os
V = App.Vector
OUTDIR = globals().get("OUTDIR", "/home/null/Projects/spider-bot/print/")
DFL = float(globals().get("DFL", 0.03))
def on_bed(s, down):
    s = s.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), 90 if down == "low" else -90)   # low y -> low z, or high y -> low z
    bb = s.optimalBoundingBox(); s.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin)); return s   # BoundBox is loose on splines
REP = {}
for name, (path, down) in SRC.items():
    s = Part.read(path) if isinstance(path, str) else path
    if len(s.Solids) != 1: print("   %s: %d solids, skipped" % (name, len(s.Solids))); continue
    b = on_bed(s, down)
    m = MeshPart.meshFromShape(Shape=b, LinearDeflection=DFL, AngularDeflection=0.2, Relative=False)
    f = os.path.join(OUTDIR, name + ".stl"); m.write(f)
    bb = b.BoundBox
    touch = sum(f.Area for f in m.Facets if max(p[2] for p in f.Points) < 0.01)     # mesh area lying on the bed
    REP[name] = dict(size=(round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)), bed_area=round(touch, 1),
                     facets=m.CountFacets, solid=m.isSolid(), selfint=len(m.getSelfIntersections()) if m.hasSelfIntersections() else 0)
    print("   %s: %s" % (name, REP[name]), flush=True)
