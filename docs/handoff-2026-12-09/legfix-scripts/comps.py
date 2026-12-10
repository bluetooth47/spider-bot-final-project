exec(open("/tmp/legfix/common.py").read())
r = Part.read("/tmp/legfix/out/%s.brep" % NAME)
m = MeshPart.meshFromShape(Shape=r, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
for c in m.getSeparateComponents():
    b = c.BoundBox; print("   piece %d facets area %.3f at (%.2f, %.2f, %.2f) size %.2f x %.2f x %.2f" % (c.CountFacets, c.Area, b.Center.x, b.Center.y, b.Center.z, b.XLength, b.YLength, b.ZLength), flush=True)
    if c.CountFacets < 2000:
        for i, f in enumerate(r.Faces):
            if f.BoundBox.isInside(b.Center) and abs(f.Area - c.Area) / c.Area < 0.03: print("     = face", i + 1, f.Surface.__class__.__name__, round(f.Area, 3), [(e.Curve.__class__.__name__, round(e.Length, 3), len(r.ancestorsOfType(e, Part.Face))) for e in f.Edges])
print("   holes in the mesh (free edges):", len(m.getFreeEdges()) if hasattr(m, "getFreeEdges") else "n/a", flush=True)
