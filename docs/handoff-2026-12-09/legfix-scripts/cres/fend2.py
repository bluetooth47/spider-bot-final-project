import Part, FreeCAD as App, math
V=App.Vector
exec(open("/tmp/legfix/common.py").read())
T,GAP,RK=4.0,0.3,4.5; OFF=T+GAP; RC=RK+GAP; RI=3.0; RM=7.5
s=Part.read("/tmp/legfix/out/F_EndLegs_Shape.brep")
P={}
for e in s.Edges:
    try: c=e.Curve
    except Exception: continue
    if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.01: P.setdefault((round(c.Center.x,3),round(c.Center.z,3)),set()).add(round(c.Center.y,2))
knee=[k for k,v in P.items() if len(v)>=4][0]; ys=sorted(P[knee]); c=(ys[1]+ys[2])/2; px,pz=knee
ref=[k for k,v in P.items() if k!=knee and min(v)>c][0]; base=math.atan2(ref[1]-pz,ref[0]-px)
print("   F_End knee",knee,"ys",ys,"ref",ref, "valid src",s.isValid(), "bop", stat(s)["bop"][:60])
ring=Part.makeCylinder(14,T+2*GAP,V(px,c-T/2-GAP,pz),V(0,1,0)).cut(Part.makeCylinder(RC,T+2*GAP,V(px,c-T/2-GAP,pz),V(0,1,0)))
def crescent(CEN,SPAN,shrink,fil):
    a0=base+math.radians(CEN-SPAN/2); a1=base+math.radians(CEN+SPAN/2); y0=c-OFF-T/2+shrink; H=2*OFF+T-2*shrink
    out=[]
    for i in range(31):
        t=i/30; a=a0+(a1-a0)*t; r=(RK-0.1)+(RM-RK+0.1)*math.sin(math.pi*t)**2; out.append(V(px+r*math.cos(a),y0,pz+r*math.sin(a)))
    bs=Part.BSplineCurve(); bs.interpolate(out); am=(a0+a1)/2
    inner=Part.Arc(V(px+RI*math.cos(a1),y0,pz+RI*math.sin(a1)),V(px+RI*math.cos(am),y0,pz+RI*math.sin(am)),V(px+RI*math.cos(a0),y0,pz+RI*math.sin(a0))).toShape()
    w=Part.Wire([bs.toShape(),Part.makeLine(out[-1],inner.Vertexes[0].Point),inner,Part.makeLine(inner.Vertexes[-1].Point,out[0])])
    web=Part.Face(w).extrude(V(0,H,0))
    if fil:
        es=[e for e in web.Edges if abs(e.BoundBox.YLength)<1e-6 and e.Length>3 and math.hypot(e.CenterOfMass.x-px,e.CenterOfMass.z-pz)>RK]
        web=web.makeFillet(fil,es)
    web=web.cut(Part.makeCylinder(RC,T+2*GAP,V(px,c-T/2-GAP,pz),V(0,1,0))).cut(Part.makeCylinder(2.05,400,V(px,-200,pz),V(0,1,0)))
    return web
st=s.cut(ring)
for CEN,SPAN,shrink,fil in ():
    web=crescent(CEN,SPAN,shrink,fil)
    r=st.fuse(web)
    try: r=r.removeSplitter()
    except Exception: pass
    print("   cen %d span %d shrink %.2f fillet %.1f: web valid %s; result solids %d valid %s vol %.1f"%(CEN,SPAN,shrink,fil,web.isValid(),len(r.Solids),r.isValid(),r.Volume),flush=True)
    if len(r.Solids)==1 and r.isValid():
        r=Part.Shape(r.Solids[0]); r.exportBrep("/tmp/legfix/cres/F_EndLegs_Shape.brep"); print("   SAVED", stat(r)); break
print("   --- cleanup tries")
web=crescent(-94,120,0,1.5)
def tryit(tag,base_):
    try:
        st_=base_.cut(ring); r=st_.fuse(web)
        try: r=r.removeSplitter()
        except Exception: pass
        print("   %s: solids %d valid %s vol %.1f"%(tag,len(r.Solids),r.isValid(),r.Volume),flush=True)
        if len(r.Solids)==1 and r.isValid(): return Part.Shape(r.Solids[0])
    except Exception as ex: print("   %s: error %s"%(tag,ex),flush=True)
cands=[]
a=s.copy(); a.fix(1e-3,1e-3,1e-2); cands.append(("fix 1e-3",a))
b=s.removeSplitter(); cands.append(("removeSplitter",b))
try:
    c_=Part.Solid(Part.Shell([f.copy() for f in s.Faces])); cands.append(("reshell",c_))
except Exception as ex: print("   reshell err",ex)
src=Part.read("/tmp/legfix/src/F_EndLegs_Shape.brep"); cands.append(("unrepaired src",src))
d_=s.copy()
try: d_.sewShape(); cands.append(("sew",Part.Solid(Part.Shell(d_.Faces)) if not d_.Solids else Part.Shape(d_.Solids[0])))
except Exception as ex: print("   sew err",ex)
for tag,bs_ in cands:
    r=tryit(tag,bs_)
    if r is not None:
        r.exportBrep("/tmp/legfix/cres/F_EndLegs_Shape.%s.brep"%tag.replace(" ","_")); print("   SAVED",tag,stat(r))
