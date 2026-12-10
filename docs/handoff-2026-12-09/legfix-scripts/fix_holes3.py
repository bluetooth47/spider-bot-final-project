exec(open("/tmp/legfix/common.py").read()); exec(open("/tmp/legfix/axes.py").read())
s = Part.read("/tmp/legfix/src/%s.brep" % NAME)
axes = hole_axes(s); print("   axes:", [(tuple(round(v, 2) for v in c), tuple(round(v, 3) for v in n)) for c, n in axes], flush=True)
for r0 in (2.05, 2.06):
    r = s
    for c, a in axes: r = r.cut(Part.makeCylinder(r0, 400, c - a * 200, a))
    d = r.cut(s).Volume + s.cut(r).Volume
    print("   recut %.2f" % r0, stat(r), mstat(r), "dVol %.4f symdiff %.4f" % (r.Volume - s.Volume, d), flush=True)
    r.exportBrep("/tmp/legfix/out/%s.recut%.2f.brep" % (NAME, r0))
