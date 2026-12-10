import FreeCAD, Part, numpy as np, math
exec(open('/home/null/Projects/spider-bot/docs/cad-scripts/legs_final.py').read())
def Pv(s): return np.array([[v.X,v.Y,v.Z] for v in s.Vertexes])
def pins(s):
    out={}
    for e in s.Edges:
        try: c=e.Curve
        except Exception: continue
        if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.01: out.setdefault((round(c.Center.x,5),round(c.Center.z,5)),set()).add(round(c.Center.y,3))
    return out
def roles(s,j,a,b):
    P=pins(s); knee=[k for k,v in P.items() if len(v)>=4][0]; ys=sorted(P[knee]); c=(ys[1]+ys[2])/2
    inner=[k for k in P if k!=knee and max(P[k])<c][0]; outer=[k for k in P if k!=knee and min(P[k])>c][0]
    return {j:list(knee),a:list(inner),b:list(outer)}
BRIDGE=globals().get("BRIDGE")   # None = the original fork_bridge
def build_fork(k,nm,f):
    D=DEPTH[0 if k in (0,3) else 1]; c,d89=D["c"],D["d89"]
    j,a,b,body_end,bc={"B":("6","2","8",2.25+T/2,(-90,110)),"F":("7","4","9",3.25+T/2,(65,70))}[nm]
    ease="late" if (nm=="F" and k in (1,2)) else None
    br=fork_bridge(f,j,c,bc[0],bc[1],b) if BRIDGE is None else BRIDGE(f,j,c,nm,k,b)
    ps=[bar(f[j],f[a],c-OFF,body_end,ease=ease),bar(f[j],f[b],c+OFF,d89-OFF/2),knuckle(f[j],c-OFF,r=R),knuckle(f[j],c+OFF,r=R),knuckle(f[a],body_end,r=R),knuckle(f[b],d89-OFF/2,r=R),br]
    sh=ps[0]
    for q in ps[1:]: sh=sh.fuse(q)
    try: sh=sh.removeSplitter()
    except Exception: pass
    return holes(sh,[f[j],f[a],f[b]])
RES={}
for k,tag in ((0,"EndLegs"),(1,"MidLegs")):
    for nm,(j,a,b) in (("B",("6","2","8")),("F",("7","4","9"))):
        ref=Part.read("/tmp/legfix/src/%s_%s_Shape.brep"%(nm,tag))
        f=roles(ref,j,a,b)
        sh=build_fork(k,nm,f)
        A,Bv=Pv(sh),Pv(ref); d=np.sqrt(((Bv[:,None]-A[None])**2).sum(-1)).min(1)
        print("   %s_%s rebuilt: saved verts matched median %.4f, %d/%d within 0.01, max %.3f; vol %.1f vs %.1f"%(nm,tag,float(np.median(d)),int((d<0.01).sum()),len(Bv),float(d.max()),sh.Volume,ref.Volume),flush=True)
        RES[(nm,tag)]=sh
print("   --- near-knee agreement (saved vertices by distance from the knee)")
for (nm,tag),sh in RES.items():
    ref=Part.read("/tmp/legfix/src/%s_%s_Shape.brep"%(nm,tag))
    j,a,b={"B":("6","2","8"),"F":("7","4","9")}[nm]; f=roles(ref,j,a,b)
    A,Bv=Pv(sh),Pv(ref); d=np.sqrt(((Bv[:,None]-A[None])**2).sum(-1)).min(1)
    rk=np.hypot(Bv[:,0]-f[j][0],Bv[:,2]-f[j][1])
    for lo,hi in ((0,6),(6,8),(8,10),(10,12),(12,14)):
        m=(rk>=lo)&(rk<hi)
        print("   %s_%s r %d-%d: %d verts, max dev %.4f"%(nm,tag,lo,hi,int(m.sum()),float(d[m].max()) if m.any() else -1),flush=True)
