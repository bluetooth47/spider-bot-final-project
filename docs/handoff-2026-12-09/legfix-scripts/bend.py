exec(open("/tmp/legfix/common.py").read())
s=Part.read("/tmp/legfix/out/B_EndLegs_Shape.brep")
for tol in (1e-4,1e-3,5e-3):
    t=s.copy(); t.fix(tol,tol,tol*10)
    print("   fix",tol,stat(t),flush=True)
    if "ok" in stat(t)["bop"]: t.exportBrep("/tmp/legfix/out/B_EndLegs_Shape.fixed.brep"); break
