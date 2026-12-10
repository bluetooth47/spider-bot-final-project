exec(open("/tmp/legfix/common.py").read())
for NAME in NAMES:
    s = Part.read("/tmp/legfix/src/%s.brep" % NAME)
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
    tot = m.Area
    bad = []
    for i, f in enumerate(s.Faces):
        mf = MeshPart.meshFromShape(Shape=f, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
        if f.Area > 0.01 and (mf.CountFacets == 0 or abs(mf.Area - f.Area) / f.Area > 0.02):
            bad.append((i + 1, f.Surface.__class__.__name__, round(f.Area, 3), mf.CountFacets, round(mf.Area, 3)))
    print("  %s: B-rep area %.2f, mesh area %.2f; faces that mesh badly: %s" % (NAME, s.Area, tot, bad), flush=True)
