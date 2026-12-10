# Rebuild B's knee bridge as a true annular sector (the original's outer edge was a straight chord,
# so the R+GAP clearance cut for D left two 0.4 mm2 slivers). Same intent: centred -90 deg from B->8, 110 deg span.
import Part, FreeCAD as App, math, sys
exec(open("/tmp/legfix/common.py").read())
V=App.Vector
T,GAP,R=4.0,0.3,4.5; OFF=T+GAP
RO=float(globals().get("RO",7.2)); RI=2.6; CENS={"B_EndLegs":(95.0,100.0),"B_MidLegs":(-75.0,110.0)}; SPAN=float(globals().get("SPAN",110.0))
def pins(s):
    P={}
    for e in s.Edges:
        try: c=e.Curve
        except Exception: continue
        if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.01:
            P.setdefault((round(c.Center.x,3),round(c.Center.z,3)),set()).add(round(c.Center.y,2))
    return P
for n in ["B_EndLegs","B_MidLegs"]:
    s=Part.read("/tmp/legfix/out/%s_Shape.brep"%n)
    P=pins(s); knee=[k for k,v in P.items() if len(v)>=4][0]; ys=sorted(P[knee]); c=(ys[1]+ys[2])/2
    px,pz=knee
    j8=[k for k,v in P.items() if k!=knee and min(v)>c][0]     # joint 8 is on the outer (+y) side
    base=math.atan2(j8[1]-pz,j8[0]-px)
    CEN,SPAN=CENS[n]
    a0=base+math.radians(CEN-SPAN/2); a1=base+math.radians(CEN+SPAN/2)
    y0=c-OFF-T/2; H=2*OFF+T
    def pt(r,a): return V(px+r*math.cos(a),y0,pz+r*math.sin(a))
    am=(a0+a1)/2
    outer=Part.Arc(pt(RO,a0),pt(RO,am),pt(RO,a1)).toShape(); inner=Part.Arc(pt(RI,a1),pt(RI,am),pt(RI,a0)).toShape()
    w=Part.Wire([outer,Part.makeLine(pt(RO,a1),pt(RI,a1)),inner,Part.makeLine(pt(RI,a0),pt(RO,a0))])
    web=Part.Face(w).extrude(V(0,H,0))
    try: web=web.makeFillet(1.0,web.Edges)
    except Exception as ex: print("   fillet skipped",ex)
    web=web.cut(Part.makeCylinder(R+GAP,T+2*GAP,V(px,c-T/2-GAP,pz),V(0,1,0)))
    web=web.cut(Part.makeCylinder(2.05,400,V(px,-200,pz),V(0,1,0)))
    new=None
    for fz in (0.0,1e-4,1e-3,5e-3):
        cand=s.fuse(web) if fz==0 else s.fuse([web],fz)
        try: cand=cand.removeSplitter()
        except Exception: pass
        print("   fuse fuzzy",fz,"solids",len(cand.Solids),"vol %.2f"%cand.Volume, "valid",cand.isValid(), flush=True)
        if len(cand.Solids)==1 and cand.isValid() and cand.Volume>s.Volume: new=Part.Shape(cand.Solids[0]); break
    if new is None: print("   FAILED",n); continue
    slab=Part.makeCylinder(12,T+2*GAP-0.4,V(px,c-T/2-GAP+0.2,pz),V(0,1,0))
    g=new.common(slab).Volume/(T+2*GAP-0.4)
    print("   %s knee (%.2f,%.2f) c %.2f base %.1f deg; gap section now %.2f mm2 (was 0.81); vol %.2f -> %.2f"%(n,px,pz,c,math.degrees(base),g,s.Volume,new.Volume), stat(new), flush=True)
    new.exportBrep("/tmp/legfix/web/%s_Shape.brep"%n)
