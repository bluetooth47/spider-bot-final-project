# Fork bridges, take 3: strip the old chord-cut bridge, add a smooth crescent web that is tangent to the
# knuckle at both ends and swells to RM in the middle, placed in the sector D never sweeps (frames-wide).
import Part, FreeCAD as App, math
exec(open("/tmp/legfix/common.py").read())
V=App.Vector
T,GAP,RK=4.0,0.3,4.5; OFF=T+GAP; RC=RK+GAP; RI=3.0
RM=float(globals().get("RM",7.5))
JOBS={  # name: (source brep, fork joint index in pins: 'knee' found by 4 y-levels, ref = the arm on the +y cheek, centre deg, span deg, old bridge (centre, span))
 "B_EndLegs":("/tmp/legfix/out/B_EndLegs_Shape.prebridge.brep", 95.0,120.0, (-90,110)),
 "B_MidLegs":("/tmp/legfix/out/B_MidLegs_Shape.prebridge.brep",-41.0,120.0, (-90,110)),
 "F_EndLegs":("/tmp/legfix/out/F_EndLegs_Shape.brep",          -94.0,120.0, (65,70)),
 "F_MidLegs":("/tmp/legfix/out/F_MidLegs_Shape.brep",         -165.5,120.0, (65,70)),
}
ONLY=globals().get("ONLY")
def pins(s):
    P={}
    for e in s.Edges:
        try: c=e.Curve
        except Exception: continue
        if isinstance(c,Part.Circle) and abs(c.Radius-2.05)<0.01:
            P.setdefault((round(c.Center.x,3),round(c.Center.z,3)),set()).add(round(c.Center.y,2))
    return P
def gapsec(s,px,pz,c):
    slab=Part.makeCylinder(12,T+2*GAP-0.4,V(px,c-T/2-GAP+0.2,pz),V(0,1,0))
    return s.common(slab).Volume/(T+2*GAP-0.4)
for n,(path,CEN,SPAN,OLD) in JOBS.items():
    if ONLY and n not in ONLY: continue
    s=Part.read(path)
    P=pins(s); knee=[k for k,v in P.items() if len(v)>=4][0]; ys=sorted(P[knee]); c=(ys[1]+ys[2])/2; px,pz=knee
    ref=[k for k,v in P.items() if k!=knee and min(v)>c][0]
    base=math.atan2(ref[1]-pz,ref[0]-px)
    g0=gapsec(s,px,pz,c)
    # 1. strip the old bridge from the gap layer only (nothing else of the fork lives between the cheeks beyond D's clearance)
    ring=Part.makeCylinder(14,T+2*GAP,V(px,c-T/2-GAP,pz),V(0,1,0)).cut(Part.makeCylinder(RC,T+2*GAP,V(px,c-T/2-GAP,pz),V(0,1,0)))
    st=s.cut(ring); sols=st.Solids
    removed=s.common(ring).Volume; bad=[0]*len(sols)
    print("   %s strip: removed %.2f mm3 from the gap layer, pieces %d (all kept; the crescent rejoins them), valid %s"%(n,removed,len(sols),st.isValid()),flush=True)
    g1=gapsec(st,px,pz,c)
    # 2. crescent: r(t) = RK-0.1 + (RM-RK+0.1)*sin^2(pi t), tangent to the knuckle at both ends
    a0=base+math.radians(CEN-SPAN/2); a1=base+math.radians(CEN+SPAN/2)
    y0=c-OFF-T/2; H=2*OFF+T
    N=31; out=[]
    for i in range(N):
        t=i/(N-1); a=a0+(a1-a0)*t; r=(RK-0.1)+(RM-RK+0.1)*math.sin(math.pi*t)**2
        out.append(V(px+r*math.cos(a),y0,pz+r*math.sin(a)))
    bs=Part.BSplineCurve(); bs.interpolate(out)
    am=(a0+a1)/2
    inner=Part.Arc(V(px+RI*math.cos(a1),y0,pz+RI*math.sin(a1)),V(px+RI*math.cos(am),y0,pz+RI*math.sin(am)),V(px+RI*math.cos(a0),y0,pz+RI*math.sin(a0))).toShape()
    w=Part.Wire([bs.toShape(),Part.makeLine(out[-1],inner.Vertexes[0].Point),inner,Part.makeLine(inner.Vertexes[-1].Point,out[0])])
    web=Part.Face(w).extrude(V(0,H,0))
    # round the two outer (y) faces' edges so it reads like the lofted arms
    try:
        es=[e for e in web.Edges if abs(e.BoundBox.YLength)<1e-6 and e.Length>3 and math.hypot(e.CenterOfMass.x-px,e.CenterOfMass.z-pz)>RK]
        web=web.makeFillet(1.5,es)
    except Exception as ex: print("   %s fillet 1.5 skipped: %s"%(n,ex))
    web=web.cut(Part.makeCylinder(RC,T+2*GAP,V(px,c-T/2-GAP,pz),V(0,1,0)))
    web=web.cut(Part.makeCylinder(2.05,400,V(px,-200,pz),V(0,1,0)))
    new=None
    for fz in (0.0,1e-4,1e-3,5e-3,1e-2):
        cand=st.fuse(web) if fz==0 else st.fuse([web],fz)
        try: cand=cand.removeSplitter()
        except Exception: pass
        print('   fuse',fz,len(cand.Solids),cand.isValid(),round(cand.Volume,1),flush=True) if n=='F_EndLegs' else None
        if len(cand.Solids)==1 and cand.isValid() and cand.Volume>st.Volume: new=Part.Shape(cand.Solids[0]); break
    if new is None:
        # fallback order: fuse into the untouched part first, then clear the gap layer outside the crescent
        try:
            prism=Part.Face(w).extrude(V(0,H,0))
            cand=s.fuse(web).cut(ring.cut(prism))
            try: cand=cand.removeSplitter()
            except Exception: pass
            print('   fallback',len(cand.Solids),cand.isValid(),round(cand.Volume,1),flush=True)
            if len(cand.Solids)==1 and cand.isValid(): new=Part.Shape(cand.Solids[0])
        except Exception as ex: print('   fallback failed',ex)
    if new is None: print("   FAILED fuse",n); continue
    g2=gapsec(new,px,pz,c)
    print("   %s: old-bridge faces %d; gap section %.2f -> stripped %.2f -> crescent %.2f mm2; vol %.1f -> %.1f"%(n,len(bad),g0,g1,g2,s.Volume,new.Volume), stat(new), flush=True)
    new.exportBrep("/tmp/legfix/cres/%s_Shape.brep"%n)
