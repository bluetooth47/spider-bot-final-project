import FreeCAD, Part, numpy as np, json
exec(open('/home/null/Projects/spider-bot/docs/cad-scripts/legs_final.py').read())
def P(s): return np.array([[v.X,v.Y,v.Z] for v in s.Vertexes])
def pins(s):
    out={}
    for e in s.Edges:
        try: c=e.Curve
        except Exception: continue
        if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.01: out.setdefault((round(c.Center.x,4),round(c.Center.z,4)),set()).add(round(c.Center.y,2))
    return out
_mid=midstance
F_EXACT={}
for k,tag in ((0,"EndLegs"),(1,"MidLegs")):
    f=dict(_mid(k))
    B=Part.read("/tmp/legfix/src/B_%s_Shape.brep"%tag); F_=Part.read("/tmp/legfix/src/F_%s_Shape.brep"%tag)
    pb,pf=pins(B),pins(F_)
    def near(pp,key):
        return min(pp,key=lambda q:(q[0]-f[key][0])**2+(q[1]-f[key][1])**2)
    new=dict(f)
    for key,pp in (("2",pb),("6",pb),("8",pb),("4",pf),("7",pf),("9",pf)):
        q=near(pp,key); print("   %s joint %s frames %s -> saved %s (moved %.3f)"%(tag,key,[round(x,3) for x in f[key]],q,((q[0]-f[key][0])**2+(q[1]-f[key][1])**2)**0.5)); new[key]=[q[0],q[1]]
    F_EXACT[k]=new
json.dump({str(k):v for k,v in F_EXACT.items()},open('/tmp/legfix/rb/midstance_exact.json','w'))
midstance=lambda k: F_EXACT[0 if k in (0,3) else 1]
for k,tag in ((0,"EndLegs"),(1,"MidLegs")):
    parts=build_type(k)
    for nm in ("B","F"):
        sh=parts[nm].copy(); sh.Placement=FreeCAD.Placement()
        ref=Part.read("/tmp/legfix/src/%s_%s_Shape.brep"%(nm,tag))
        a,b=P(sh),P(ref); d=np.sqrt(((b[:,None]-a[None])**2).sum(-1)).min(1)
        print("   REBUILT %s_%s: saved verts matched median %.4f, %d/%d within 0.01, max %.3f"%(nm,tag,float(np.median(d)),int((d<0.01).sum()),len(b),float(d.max())),flush=True)
