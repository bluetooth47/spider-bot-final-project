import FreeCAD, Part, numpy as np
exec(open('/home/null/Projects/spider-bot/docs/cad-scripts/legs_final.py').read())
def P(s): return np.array([[v.X,v.Y,v.Z] for v in s.Vertexes])
for k,tag in ((0,"EndLegs"),(1,"MidLegs")):
    parts=build_type(k)
    for nm in ("B","F"):
        sh=parts[nm].copy(); sh.Placement=FreeCAD.Placement()
        ref=Part.read("/tmp/legfix/src/%s_%s_Shape.brep"%(nm,tag))
        a,b=P(sh),P(ref)
        d=np.sqrt(((b[:,None]-a[None])**2).sum(-1)).min(1)
        print("   %s_%s rebuilt verts %d vs saved %d; saved verts matched: median %.4f, %d/%d within 0.01; vol %.1f vs %.1f"%(nm,tag,len(a),len(b),np.median(d),(d<0.01).sum(),len(b),sh.Volume,ref.Volume),flush=True)
import itertools
def axes(s):
    p=s.PrincipalProperties; return np.array([list(p[k]) for k in ("FirstAxisOfInertia","SecondAxisOfInertia","ThirdAxisOfInertia")]).T
print("   --- rigid fit")
for k,tag in ((0,"EndLegs"),(1,"MidLegs")):
    sh=build_type(k)["B"].copy(); sh.Placement=FreeCAD.Placement()
    ref=Part.read("/tmp/legfix/src/B_%s_Shape.brep"%tag)
    a,b=P(sh),P(ref); ca=np.array(sh.Solids[0].CenterOfMass); cb=np.array(ref.Solids[0].CenterOfMass)
    Aa,Ab=axes(sh.Solids[0]),axes(ref.Solids[0]); best=None
    for s3 in itertools.product([1,-1],repeat=3):
        R=Ab@np.diag(s3)@Aa.T
        q=(a-ca)@R.T+cb; d=np.sqrt(((b[:,None]-q[None])**2).sum(-1)).min(1)
        if best is None or np.median(d)<best[0]: best=(np.median(d),(d<0.01).sum(),np.linalg.det(R),R,cb-R@ca)
    print("   B_%s fit: median %.4f, %d/%d within 0.01, det %+.0f, t %s"%(tag,best[0],best[1],len(b),best[2],np.round(best[4],3)),flush=True)
