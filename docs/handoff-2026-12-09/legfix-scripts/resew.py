exec(open("/tmp/legfix/common.py").read())
src = Part.read("/tmp/legfix/src/%s.brep" % NAME); r = Part.read("/tmp/legfix/out/%s.brep" % NAME)
m0 = MeshPart.meshFromShape(Shape=src, LinearDeflection=0.01, AngularDeflection=0.1, Relative=False)
m1 = MeshPart.meshFromShape(Shape=r, LinearDeflection=0.01, AngularDeflection=0.1, Relative=False)
print("   mesh volume repaired %.3f  (original B-rep volume %.3f)" % (m1.Volume, src.Volume), flush=True)
# what makes it invalid?
try: r.check(True)
except Exception as e: print("   check:", " | ".join(l.strip() for l in str(e).splitlines() if l.strip())[:500], flush=True)
open_edges = [e for e in r.Edges if len(r.ancestorsOfType(e, Part.Face)) == 1 and not any(f.isSame(f) and e.isSeam(f) for f in r.ancestorsOfType(e, Part.Face))]
print("   edges with only one face:", len(open_edges), [(round(e.Length, 3), e.Curve.__class__.__name__) for e in open_edges][:12], flush=True)
sh = Part.Shell(r.Faces); sh.sewShape(); so = Part.Solid(sh); so.fix(1e-5, 1e-6, 1e-4)
print("   resewn:", stat(so), mstat(so), "shell closed", so.Shells[0].isClosed() if so.Shells else None, flush=True)
so.exportBrep("/tmp/legfix/out/%s.resewn.brep" % NAME)
