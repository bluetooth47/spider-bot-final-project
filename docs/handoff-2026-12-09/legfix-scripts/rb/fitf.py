import FreeCAD, Part, numpy as np, itertools
exec(open('/home/null/Projects/spider-bot/docs/cad-scripts/legs_final.py').read())
def P(s): return np.array([[v.X,v.Y,v.Z] for v in s.Vertexes])
def axes(s):
    p=s.PrincipalProperties; return np.array([list(p[k]) for k in ("FirstAxisOfInertia","SecondAxisOfInertia","ThirdAxisOfInertia")]).T
for k,tag in ((0,"EndLegs"),(1,"MidLegs")):
    parts=build_type(k)
    for nm in ("B","F"):
        sh=parts[nm].copy(); sh.Placement=FreeCAD.Placement()
        ref=Part.read("/tmp/legfix/src/%s_%s_Shape.brep"%(nm,tag))
        a,b=P(sh),P(ref); ca=np.array(sh.Solids[0].CenterOfMass); cb=np.array(ref.Solids[0].CenterOfMass)
        Aa,Ab=axes(sh.Solids[0]),axes(ref.Solids[0]); best=None
        for s3 in itertools.product([1,-1],repeat=3):
            R=Ab@np.diag(s3)@Aa.T
            if np.linalg.det(R)<0: continue
            q=(a-ca)@R.T+cb; d=np.sqrt(((b[:,None]-q[None])**2).sum(-1)).min(1)
            if best is None or np.median(d)<best[0]: best=(float(np.median(d)),int((d<0.05).sum()),float(d.max()))
        bb=sh.BoundBox; rb=ref.BoundBox
        print("   %s_%s fit median %.4f, %d/%d within 0.05, max %.2f; bbox rebuilt %.1f %.1f %.1f saved %.1f %.1f %.1f"%(nm,tag,best[0],best[1],len(b),best[2],bb.XLength,bb.YLength,bb.ZLength,rb.XLength,rb.YLength,rb.ZLength),flush=True)
