import Part, FreeCAD as App, math
exec(open("/tmp/legfix/common.py").read())
V=App.Vector
ONLY=globals().get("ONLY",["B_EndLegs"]); RAD=float(globals().get("RAD",0.8))
def pins(s):
    P={}
    for e in s.Edges:
        try: c=e.Curve
        except Exception: continue
        if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.01: P.setdefault((round(c.Center.x,3),round(c.Center.z,3)),set()).add(round(c.Center.y,2))
    return P
for n in ONLY:
    s=Part.read("/tmp/legfix/cres/final_%s_Shape.brep"%n)
    P=pins(s); knee=[k for k,v in P.items() if len(v)>=4][0]; px,pz=knee
    def r(p): return math.hypot(p.x-px,p.z-pz)
    sharp=[]
    for i,e in enumerate(s.Edges):
        fs=s.ancestorsOfType(e,Part.Face)
        if len(fs)!=2: continue
        mids=[e.valueAt(e.FirstParameter+(e.LastParameter-e.FirstParameter)*t) for t in (0.25,0.5,0.75)]
        if not all(3.0<r(p)<9.0 for p in mids): continue
        try: c=e.Curve
        except Exception: c=None
        if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.02: continue
        # dihedral angle at the middle
        p=mids[1]
        n1=fs[0].normalAt(*fs[0].Surface.parameter(p)); n2=fs[1].normalAt(*fs[1].Surface.parameter(p))
        ang=math.degrees(n1.getAngle(n2))
        if ang>25: sharp.append((i,ang,e.Length))
    print("   %s: %d sharp edges in the knee zone"%(n,len(sharp)),flush=True)
    cur=s; done=0; skipped=0
    for i,ang,L in sorted(sharp,key=lambda x:-x[1]):
        # find the same edge in the current shape by its midpoint
        e0=s.Edges[i]; mp=e0.valueAt((e0.FirstParameter+e0.LastParameter)/2)
        cand=[e for e in cur.Edges if e.distToShape(Part.Vertex(mp))[0]<1e-4 and abs(e.Length-L)<1e-3]
        if not cand: skipped+=1; continue
        ok=False
        for rad in (RAD,RAD/2,0.3):
            if rad>L/2+0.2 and rad>0.3: continue
            try:
                t=cur.makeFillet(rad,[cand[0]])
                if t.isValid() and len(t.Solids)==1: cur=Part.Shape(t.Solids[0]); done+=1; ok=True; break
            except Exception: pass
        if not ok: skipped+=1
    print("   %s: filleted %d, could not fillet %d; valid %s"%(n,done,skipped,cur.isValid()),flush=True)
    cur.exportBrep("/tmp/legfix/cres/smooth_%s_Shape.brep"%n)
