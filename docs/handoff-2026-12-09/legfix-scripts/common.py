import FreeCAD as App, Part, Mesh, MeshPart, sys, json
def mstat(s, dfl=0.03):
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=dfl, AngularDeflection=0.2, Relative=False)
    return dict(comps=m.countComponents(), selfint=len(m.getSelfIntersections()) if m.hasSelfIntersections() else 0, solid=m.isSolid())
def stat(s):
    try: s.check(True); bop = "ok"
    except Exception as e: bop = "FAIL " + " | ".join(l.strip() for l in str(e).splitlines() if "Error" in l)[:200]
    return dict(valid=s.isValid(), solids=len(s.Solids), bop=bop, tinyF=sum(1 for f in s.Faces if f.Area < 0.05), tinyE=sum(1 for e in s.Edges if e.Length < 0.05), vol=round(s.Volume, 3))
def load(name):
    return Part.read("/tmp/legfix/src/%s.brep" % name) if False else None
