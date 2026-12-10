exec(open("/tmp/legfix/common.py").read())
def bad_faces(s):
    out = []
    for f in s.Faces:
        if f.Area > 0.05:
            mf = MeshPart.meshFromShape(Shape=f, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
            if mf.CountFacets == 0 or abs(mf.Area - f.Area) / f.Area > 0.02: out.append(f)
    return out
def meshvol(s):
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.01, AngularDeflection=0.1, Relative=False); m.harmonizeNormals()
    return abs(m.Volume), m.countComponents(), m.isSolid()
for NAME in NAMES:
    s = Part.read("/tmp/legfix/src/%s.brep" % NAME)
    # where else are the stray open-wire edges used?
    bf = bad_faces(s); reps = []
    for f in bf:
        stray = [e for w in f.Wires if not w.isClosed() for e in w.Edges]
        users = [len(s.ancestorsOfType(e, Part.Face)) for e in stray]
        closed = [w for w in f.Wires if w.isClosed()]
        g = Part.makeFace(closed, "Part::FaceMakerBullseye"); g = g if g.ShapeType == "Face" else g.Faces[0]
        p = f.CenterOfMass if f.isInside(f.CenterOfMass, 1e-6, True) else f.Vertexes[0].Point
        u, v = f.Surface.parameter(p); ug, vg = g.Surface.parameter(p)
        if f.normalAt(u, v).dot(g.normalAt(ug, vg)) < 0: g.reverse()
        reps.append((f, g)); print("   face %.3f: stray edges %d used by %s faces" % (f.Area, len(stray), users), flush=True)
    r = s.replaceShape(reps) if reps else s
    if r.ShapeType != "Solid": r = r.Solids[0] if r.Solids else Part.Solid(Part.Shell(r.Faces))
    mv = meshvol(r)
    print("  ", NAME, "after", stat(r), "bad faces left", len(bad_faces(r)), "mesh vol %.3f comps %d solid %s (B-rep vol before %.3f)" % (mv[0], mv[1], mv[2], s.Volume), flush=True)
    r.exportBrep("/tmp/legfix/out/%s.brep" % NAME)
    rs = s.removeSplitter(); print("   removeSplitter alone:", stat(rs), "bad faces", len(bad_faces(rs)), flush=True)
