exec(open("/tmp/legfix/common.py").read())
name = NAME
s = Part.read("/tmp/legfix/src/%s.brep" % name)
print("==", name, "before", stat(s), mstat(s), flush=True)
holes = [f for f in s.Faces if f.Surface.__class__.__name__ == "Cylinder" and abs(f.Surface.Radius - 2.05) < 1e-6]
axes = []
for f in holes:
    a = f.Surface.Axis; c = f.Surface.Center
    if not any(abs(abs(a.dot(b)) - 1) < 1e-9 and ((c - p) - b * (c - p).dot(b)).Length < 1e-6 for p, b in axes): axes.append((c, a))
print("   sleeve-hole faces:", len(holes), "distinct axes:", len(axes), flush=True)
filled = s.defeaturing(holes)
print("   filled:", stat(filled), flush=True)
r = filled
for c, a in axes:
    a = App.Vector(a); a.normalize()
    r = r.cut(Part.makeCylinder(2.05, 400, c - a * 200, a))
r = r.removeSplitter() if False else r
st = stat(r); ms = mstat(r)
d = r.cut(s).Volume + s.cut(r).Volume
print("   recut:", st, ms, "dVol %.4f symdiff %.4f" % (r.Volume - s.Volume, d), flush=True)
r.exportBrep("/tmp/legfix/out/%s.brep" % name)
