exec(open("/tmp/legfix/common.py").read())
def bad_faces(s):
    out = []
    for f in s.Faces:
        if f.Area > 0.05:
            mf = MeshPart.meshFromShape(Shape=f, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
            if mf.CountFacets == 0 or abs(mf.Area - f.Area) / f.Area > 0.02: out.append(f)
    return out
def remake(f):
    tries = []
    try: tries.append(("face-from-wires", Part.Face(Part.Plane(f.Surface.Position if hasattr(f.Surface, "Position") else f.CenterOfMass, f.normalAt(0, 0)), f.Wires)))
    except Exception as e: pass
    try: tries.append(("makeFace", Part.makeFace(f.Wires, "Part::FaceMakerBullseye")))
    except Exception: pass
    try:
        sf = Part.ShapeFix.Face(f); sf.perform(); tries.append(("shapefix-face", sf.face()))
    except Exception: pass
    for label, g in tries:
        mg = MeshPart.meshFromShape(Shape=g, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
        if g.isValid() and mg.CountFacets and abs(mg.Area - f.Area) / f.Area < 0.02: return label, g
    return None, None
for NAME in NAMES:
    s = Part.read("/tmp/legfix/src/%s.brep" % NAME)
    bf = bad_faces(s); reps = []
    for f in bf:
        label, g = remake(f); print("   %s face area %.3f -> %s" % (NAME, f.Area, label), flush=True)
        if g is not None: reps.append((f, g))
    r = s.replaceShape(reps) if reps else s
    if r.ShapeType != "Solid":
        r = Part.Solid(Part.Shell(r.Faces)) if r.ShapeType in ("Shell", "Compound") and not r.Solids else (r.Solids[0] if r.Solids else r)
    d = r.cut(s).Volume + s.cut(r).Volume
    print("  ", NAME, "after", stat(r), mstat(r), "left bad faces:", len(bad_faces(r)), "symdiff %.4f" % d, flush=True)
    r.exportBrep("/tmp/legfix/out/%s.brep" % NAME)
