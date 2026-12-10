exec(open("/tmp/legfix/common.py").read())
s = Part.read("/tmp/legfix/src/%s.brep" % NAME)
for i, f in enumerate(s.Faces):
    if f.Surface.__class__.__name__ == "Cylinder" and abs(f.Surface.Radius - 2.05) < 1e-6 and abs(f.Area - 51.5) < 0.5:
        print("  hole face", i + 1, "area %.3f" % f.Area, "bbox", [round(v, 3) for v in (f.BoundBox.XMin, f.BoundBox.XMax, f.BoundBox.YMin, f.BoundBox.YMax, f.BoundBox.ZMin, f.BoundBox.ZMax)], flush=True)
        for e in f.Edges:
            anc = s.ancestorsOfType(e, Part.Face)
            idx = [j + 1 for j, g in enumerate(s.Faces) if any(g.isSame(a) for a in anc)]
            print("     edge %s len %.3f tol %.2g -> faces %s" % (e.Curve.__class__.__name__, e.Length, e.Tolerance, idx), flush=True)
        # the face's own wire and the free boundary
fb = Part.ShapeFix.FreeBounds(s, 1e-4, False, False) if hasattr(Part.ShapeFix, "FreeBounds") else None
print("  shell closed:", s.Shells[0].isClosed(), " free edges:", len([e for e in s.Edges if len(s.ancestorsOfType(e, Part.Face)) < 2]), flush=True)
