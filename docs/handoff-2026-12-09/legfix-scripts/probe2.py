exec(open("/tmp/legfix/common.py").read())
s = Part.read("/tmp/legfix/src/F_EndLegs_Shape.brep")
f = s.Faces[2]
print("  face 3:", f.Surface.__class__.__name__, "area %.3f wires %d tol %.2g" % (f.Area, len(f.Wires), f.Tolerance))
for wi, w in enumerate(f.Wires):
    print("   wire", wi, "closed", w.isClosed(), "edges", len(w.Edges))
    for e in w.Edges:
        print("     %-12s len %.5f tol %.2g degenerated %s  %s -> %s" % (e.Curve.__class__.__name__ if e.Length > 0 else "?", e.Length, e.Tolerance, e.isDegenerated() if hasattr(e, "isDegenerated") else "?", tuple(round(v, 3) for v in e.Vertexes[0].Point), tuple(round(v, 3) for v in e.Vertexes[-1].Point)))
print("  plane normal", f.normalAt(0, 0), " max vertex offset from plane:", max(abs((v.Point - f.CenterOfMass).dot(f.normalAt(0, 0))) for v in f.Vertexes))
print("  vertex tolerances:", sorted(set(round(v.Tolerance, 6) for v in f.Vertexes)))
