exec(open("/tmp/legfix/common.py").read())
s = Part.read("/tmp/legfix/src/%s.brep" % NAME)
holes = [f for f in s.Faces if f.Surface.__class__.__name__ == "Cylinder" and abs(f.Surface.Radius - 2.05) < 1e-6]
axes = []
for f in holes:
    a = App.Vector(f.Surface.Axis); a.normalize(); c = f.Surface.Center
    if not any(abs(abs(a.dot(b)) - 1) < 1e-9 and ((c - p) - b * (c - p).dot(b)).Length < 1e-6 for p, b in axes): axes.append((c, a))
def recut(r0):
    r = s
    for c, a in axes: r = r.cut(Part.makeCylinder(r0, 400, c - a * 200, a))
    return r
def sewn():
    sh = Part.Shell(s.Faces); sh.sewShape(); return Part.Solid(sh)
def fixed():
    r = s.copy(); r.fix(1e-4, 1e-5, 1e-3); return r
for label, fn in (("sew", sewn), ("fix", fixed), ("recut 2.05", lambda: recut(2.05)), ("recut 2.06", lambda: recut(2.06))):
    try:
        r = fn(); d = r.cut(s).Volume + s.cut(r).Volume
        print("  ", label, stat(r), mstat(r), "dVol %.4f symdiff %.4f" % (r.Volume - s.Volume, d), flush=True)
        r.exportBrep("/tmp/legfix/out/%s.%s.brep" % (NAME, label.replace(" ", "_")))
    except Exception as e: print("  ", label, "FAIL", e, flush=True)
