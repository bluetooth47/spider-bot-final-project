import FreeCAD as App, Part, Mesh, MeshPart
doc = App.openDocument("/home/null/Projects/spider-bot/cad/spoide_legs.FCStd")
def mstat(s, dfl=0.03):
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=dfl, AngularDeflection=0.2, Relative=False)
    return dict(comps=m.countComponents(), selfint=len(m.getSelfIntersections()) if m.hasSelfIntersections() else 0, solid=m.isSolid())
def stat(s):
    try: s.check(True); bop = "ok"
    except Exception as e: bop = "FAIL"
    return dict(valid=s.isValid(), solids=len(s.Solids), bop=bop, tinyF=sum(1 for f in s.Faces if f.Area < 0.05), tinyE=sum(1 for e in s.Edges if e.Length < 0.05), vol=round(s.Volume, 3))
for nm in ["F_EndLegs_Shape", "G_EndLegs_Shape"]:
    s = doc.getObject(nm).Shape
    print("==", nm, stat(s), mstat(s), flush=True)
    for dfl in (0.01, 0.005):
        print("   finer mesh", dfl, mstat(s, dfl), flush=True)
    # which faces make up the separate mesh pieces?
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
    for c in m.getSeparateComponents():
        if c.CountFacets < 1000:
            cb = c.BoundBox
            near = [i + 1 for i, f in enumerate(s.Faces) if f.BoundBox.isInside(cb.Center) and abs(f.Area - c.Area) / max(c.Area, 1e-9) < 0.05]
            print("   piece area %.2f at (%.1f,%.1f,%.1f); faces with matching area: %s" % (c.Area, cb.Center.x, cb.Center.y, cb.Center.z, near), flush=True)
            for i in near:
                f = s.Faces[i - 1]; print("     face", i, f.Surface.__class__.__name__, "edges", [(e.Curve.__class__.__name__, round(e.Length, 2), round(e.Tolerance, 5)) for e in f.Edges], "tol", round(f.Tolerance, 5), flush=True)
print("DONE")
