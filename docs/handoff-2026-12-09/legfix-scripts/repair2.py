import FreeCAD as App, Part, Mesh, MeshPart
doc = App.openDocument("/home/null/Projects/spider-bot/cad/spoide_legs.FCStd")
def mstat(s, dfl=0.03):
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=dfl, AngularDeflection=0.2, Relative=False)
    return dict(comps=m.countComponents(), selfint=len(m.getSelfIntersections()) if m.hasSelfIntersections() else 0, solid=m.isSolid())
def stat(s):
    try: s.check(True); bop = "ok"
    except Exception: bop = "FAIL"
    return dict(valid=s.isValid(), solids=len(s.Solids), bop=bop, tinyF=sum(1 for f in s.Faces if f.Area < 0.05), tinyE=sum(1 for e in s.Edges if e.Length < 0.05), vol=round(s.Volume, 3))
def sew(s, tol=1e-3):
    sh = Part.Shell(s.Faces); sh.sewShape(); sh = sh.removeSplitter() if False else sh
    so = Part.Solid(Part.Shell(sh.Faces) if sh.ShapeType != "Shell" else sh)
    so.fix(tol, tol, tol); return so
def defeat(s):
    tiny = [f for f in s.Faces if f.Area < 0.05]
    if not tiny: return s
    try: return s.defeaturing(tiny)
    except Exception as e: print("   defeaturing failed:", e); return s
# where do the nail's mesh self-intersections sit, by B-rep face?
s = doc.getObject("G_EndLegs_Shape").Shape
segs = []
for i, f in enumerate(s.Faces):
    mf = MeshPart.meshFromShape(Shape=f, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
    if mf.CountFacets and mf.hasSelfIntersections(): segs.append((i + 1, f.Surface.__class__.__name__, round(f.Area, 3), len(mf.getSelfIntersections())))
print("nail faces that self-intersect on their own:", segs, flush=True)
for nm in ["B_EndLegs_Shape", "B_MidLegs_Shape", "F_EndLegs_Shape", "F_MidLegs_Shape", "G_EndLegs_Shape", "G_MidLegs_Shape"]:
    s = doc.getObject(nm).Shape
    print("==", nm, "before", stat(s), mstat(s), flush=True)
    for label, fn in (("defeature", defeat), ("sew", sew), ("defeature+sew", lambda x: sew(defeat(x)))):
        try:
            r = fn(s); print("   ", label, stat(r), mstat(r), "dVol %.4f" % (r.Volume - s.Volume), flush=True)
        except Exception as e: print("   ", label, "FAIL", e, flush=True)
print("DONE")
