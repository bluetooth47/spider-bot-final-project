import Part, FreeCAD as App, numpy as np, itertools, json
V=App.Vector
res={}
for base in ["B_EndLegs","B_MidLegs","F_EndLegs","F_MidLegs","G_EndLegs","G_MidLegs"]:
    o=Part.read("/tmp/legfix/src/%s_Shape.brep"%base).Solids[0]; m=Part.read("/tmp/legfix/src/%s_Mirror_Shape.brep"%base).Solids[0]
    po=np.array([[v.X,v.Y,v.Z] for v in o.Vertexes]); pm=np.array([[v.X,v.Y,v.Z] for v in m.Vertexes])
    co=np.array(o.CenterOfMass); cm=np.array(m.CenterOfMass)
    def axes(s):
        p=s.PrincipalProperties; return np.array([list(p[k]) for k in ("FirstAxisOfInertia","SecondAxisOfInertia","ThirdAxisOfInertia")]).T
    Ao,Am=axes(o),axes(m)
    best=None
    for sg in itertools.product([1,-1],repeat=3):
        R=Am@np.diag(sg)@Ao.T
        if np.linalg.det(R)>0: continue
        q=(po-co)@R.T+cm
        d=np.sqrt(((q[:,None,:]-pm[None,:,:])**2).sum(-1)).min(1).max()
        if best is None or d<best[0]: best=(d,R)
    d,R=best; t=cm-R@co
    res[base]=dict(R=R.tolist(),t=t.tolist(),err=float(d))
    print("  MIR %s maxvertexerr %.5f nverts %d/%d"%(base,d,len(po),len(pm)))
json.dump(res,open("/tmp/legfix/mirror_xf.json","w"))
