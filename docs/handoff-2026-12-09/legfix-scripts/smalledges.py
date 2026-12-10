exec(open("/tmp/legfix/common.py").read())
s = Part.read("/tmp/legfix/src/%s.brep" % NAME)
print("  ShapeFix attrs:", [a for a in dir(Part.ShapeFix) if not a.startswith("_")][:30], flush=True)
def wf_fix(sh, prec):
    sf = Part.ShapeFix.Shape(sh); sf.setPrecision(prec); sf.setMaxTolerance(prec * 10); sf.perform(); r = sf.shape()
    w = Part.ShapeFix.Wireframe(r); w.setPrecision(prec); w.ModeDropSmallEdges = True
    w.fixSmallEdges(); w.fixWireGaps(); return w.shape()
for prec in (1e-4, 1e-3, 1e-2):
    try:
        r = wf_fix(s, prec)
        if r.ShapeType != "Solid" and r.Solids: r = r.Solids[0]
        d = r.cut(s).Volume + s.cut(r).Volume
        print("   wireframe fix prec", prec, r.ShapeType, stat(r), mstat(r), "symdiff %.4f" % d, flush=True)
        r.exportBrep("/tmp/legfix/out/%s.wf%g.brep" % (NAME, prec))
    except Exception as e: print("   wireframe fix prec", prec, "FAIL", e, flush=True)
m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
m.removeDuplicatedPoints(); m.removeDuplicatedFacets()
print("   mesh-level merge:", dict(comps=m.countComponents(), solid=m.isSolid(), nonman=m.hasNonManifolds(), selfint=m.hasSelfIntersections()), flush=True)
