import Part, FreeCAD as App, math
exec(open("/tmp/legfix/common.py").read())
V=App.Vector
T,GAP,RK=4.0,0.3,4.5; OFF=T+GAP; RI=3.0; RM=7.5
CR={"B_EndLegs":(95.0,120.0,(-90,110)),"B_MidLegs":(-41.0,120.0,(-90,110)),"F_EndLegs":(-120.0,100.0,(65,70)),"F_MidLegs":(-165.5,120.0,(65,70))}
ONLY=globals().get("ONLY")
def pins(s):
    P={}
    for e in s.Edges:
        try: c=e.Curve
        except Exception: continue
        if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.01: P.setdefault((round(c.Center.x,3),round(c.Center.z,3)),set()).add(round(c.Center.y,2))
    return P
for n,(cen,span,(oc,osp)) in CR.items():
    if ONLY and n not in ONLY: continue
    s=Part.read("/tmp/legfix/cres/%s_Shape.brep"%n)
    P=pins(s); knee=[k for k,v in P.items() if len(v)>=4][0]; ys=sorted(P[knee]); c=(ys[1]+ys[2])/2; px,pz=knee
    others=[k for k in P if k!=knee]
    ref=[k for k in others if min(P[k])>c][0]; base=math.atan2(ref[1]-pz,ref[0]-px)
    y0=c-OFF-T/2-1; H=2*OFF+T+2
    def ang(d): return base+math.radians(d)
    # wedge over the old bridge sector, from the knuckle radius out
    a0,a1=ang(oc-osp/2-12),ang(oc+osp/2+12); am=(a0+a1)/2
    def p(r,a): return V(px+r*math.cos(a),y0,pz+r*math.sin(a))
    wire=Part.Wire([Part.Arc(p(RK,a0),p(RK,am),p(RK,a1)).toShape(),Part.makeLine(p(RK,a1),p(10,a1)),Part.Arc(p(10,a1),p(10,am),p(10,a0)).toShape(),Part.makeLine(p(10,a0),p(RK,a0))])
    tool=Part.Face(wire).extrude(V(0,H,0))
    # keep the arms: a corridor along each arm, 8.1 wide
    for k in others:
        d=V(k[0]-px,0,k[1]-pz); L=d.Length; d.normalize(); nrm=V(-d.z,0,d.x)
        q0=V(px,y0,pz)-nrm*4.05
        box=Part.Face(Part.makePolygon([q0,q0+d*L,q0+d*L+nrm*8.1,q0+nrm*8.1,q0])).extrude(V(0,H,0))
        tool=tool.cut(box)
    # keep the new crescent
    b0,b1=ang(cen-span/2),ang(cen+span/2); out=[]
    for i in range(31):
        t=i/30; a=b0+(b1-b0)*t; r=(RK-0.1)+(RM-RK+0.1)*math.sin(math.pi*t)**2+0.05; out.append(p(r,a))
    bs=Part.BSplineCurve(); bs.interpolate(out); bm=(b0+b1)/2
    inner=Part.Arc(p(RI,b1),p(RI,bm),p(RI,b0)).toShape()
    cw=Part.Wire([bs.toShape(),Part.makeLine(out[-1],inner.Vertexes[0].Point),inner,Part.makeLine(inner.Vertexes[-1].Point,out[0])])
    tool=tool.cut(Part.Face(cw).extrude(V(0,H,0)))
    rem=s.common(tool).Volume
    r=s.cut(tool)
    try: r=r.removeSplitter()
    except Exception: pass
    print("   %s: removing %.2f mm3 of old-bridge remnant -> solids %d valid %s vol %.1f -> %.1f"%(n,rem,len(r.Solids),r.isValid(),s.Volume,r.Volume),flush=True)
    if len(r.Solids)==1 and r.isValid():
        Part.Shape(r.Solids[0]).exportBrep("/tmp/legfix/cres/%s_Shape.clean.brep"%n)
