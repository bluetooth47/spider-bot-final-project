exec(open("/tmp/legfix/common.py").read())
r = Part.read("/tmp/legfix/out/%s.brep" % NAME)
for dfl, ang in ((0.05, 0.3), (0.03, 0.2), (0.01, 0.1)):
    m = MeshPart.meshFromShape(Shape=r, LinearDeflection=dfl, AngularDeflection=ang, Relative=False)
    cs = m.getSeparateComponents()
    print("   deflection %.2f: comps %d solid %s nonmanifold %s selfint %s area %.2f/%.2f small pieces %s" % (dfl, len(cs), m.isSolid(), m.hasNonManifolds(), m.hasSelfIntersections(), m.Area, r.Area, [(c.CountFacets, round(c.Area, 4), tuple(round(v, 2) for v in c.BoundBox.Center)) for c in cs if c.CountFacets < 1000]), flush=True)
