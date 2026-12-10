import Part, FreeCAD as App, math
exec(open("/tmp/legfix/common.py").read())
V=App.Vector
CR={"B_EndLegs":(95.0,120.0),"B_MidLegs":(-41.0,120.0),"F_EndLegs":(-120.0,100.0),"F_MidLegs":(-165.5,120.0)}
def pins(s):
    P={}
    for e in s.Edges:
        try: c=e.Curve
        except Exception: continue
        if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.01: P.setdefault((round(c.Center.x,3),round(c.Center.z,3)),set()).add(round(c.Center.y,2))
    return P
for n,(cen,span) in CR.items():
    s=Part.read("/tmp/legfix/cres/%s_Shape.brep"%n)
    P=pins(s); knee=[k for k,v in P.items() if len(v)>=4][0]; ys=sorted(P[knee]); c=(ys[1]+ys[2])/2; px,pz=knee
    ref=[k for k,v in P.items() if k!=knee and min(v)>c][0]; base=math.atan2(ref[1]-pz,ref[0]-px)
    def rel(p):
        a=math.degrees(math.atan2(p.z-pz,p.x-px)-base); return (a+180)%360-180
    def r(p): return math.hypot(p.x-px,p.z-pz)
    def incres(p): return abs(((rel(p)-cen)+180)%360-180) <= span/2+3
    cand=[]
    for i,f in enumerate(s.Faces):
        vs=[v.Point for v in f.Vertexes]+[f.CenterOfMass]
        if not vs: continue
        if all(4.3<r(p)<7.6 for p in vs) and not any(incres(p) for p in vs):
            if isinstance(f.Surface,Part.Cylinder) and abs(f.Surface.Radius-4.5)<0.02: continue
            if isinstance(f.Surface,Part.Cylinder) and abs(f.Surface.Radius-4.8)<0.02: continue
            cand.append(i)
    print("   %s nub faces %s"%(n,[(i,round(s.Faces[i].Area,2),s.Faces[i].Surface.__class__.__name__,round(rel(s.Faces[i].CenterOfMass)),round(r(s.Faces[i].CenterOfMass),2)) for i in cand]),flush=True)
    if not cand: s.exportBrep("/tmp/legfix/cres/%s_Shape.clean.brep"%n); continue
    try:
        d=s.defeaturing([s.Faces[i] for i in cand])
        ok=d.isValid() and len(d.Solids)==1
        print("   %s defeatured: valid %s solids %d vol %.1f -> %.1f"%(n,d.isValid(),len(d.Solids),s.Volume,d.Volume),stat(d)["bop"][:60],flush=True)
        if ok: Part.Shape(d.Solids[0]).exportBrep("/tmp/legfix/cres/%s_Shape.clean.brep"%n)
    except Exception as ex: print("   %s defeaturing error %s"%(n,ex))
