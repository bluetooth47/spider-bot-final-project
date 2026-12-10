exec(open("/tmp/legfix/common.py").read())
def bad_faces(s):
    out = []
    for f in s.Faces:
        if f.Area > 0.05:
            mf = MeshPart.meshFromShape(Shape=f, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
            if mf.CountFacets == 0 or abs(mf.Area - f.Area) / f.Area > 0.02: out.append(f)
    return out
def remake(f):
    closed = [w for w in f.Wires if w.isClosed()]
    if len(closed) == len(f.Wires): return None
    g = Part.makeFace(closed, "Part::FaceMakerBullseye")
    if g.ShapeType != "Face": g = g.Faces[0]
    return g
for NAME in NAMES:
    s = Part.read("/tmp/legfix/src/%s.brep" % NAME)
    bf = bad_faces(s); reps = []
    for f in bf:
        g = remake(f)
        mg = MeshPart.meshFromShape(Shape=g, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False) if g else None
        print("   face area %.3f: open wires %d -> new face meshes %s (%.3f)" % (f.Area, sum(1 for w in f.Wires if not w.isClosed()), bool(mg and mg.CountFacets), mg.Area if mg else 0), flush=True)
        if g is not None: reps.append((f, g))
    r = s.replaceShape(reps) if reps else s
    if r.ShapeType != "Solid": r = r.Solids[0] if r.Solids else Part.Solid(Part.Shell(r.Faces))
    sh = r.Shells[0]
    d = r.cut(s).Volume + s.cut(r).Volume
    print("  ", NAME, "after", stat(r), mstat(r), "closed shell", sh.isClosed(), "left bad faces:", len(bad_faces(r)), "dVol %.5f symdiff %.5f" % (r.Volume - s.Volume, d), flush=True)
    r.exportBrep("/tmp/legfix/out/%s.brep" % NAME)
