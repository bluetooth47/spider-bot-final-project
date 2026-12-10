import Part, FreeCAD as App
V=App.Vector
for base in ["B_EndLegs","B_MidLegs","F_EndLegs","F_MidLegs","G_EndLegs","G_MidLegs"]:
    o=Part.read("/tmp/legfix/src/%s_Shape.brep"%base); m=Part.read("/tmp/legfix/src/%s_Mirror_Shape.brep"%base)
    best=None
    for nm,n in [("YZ",V(1,0,0)),("XZ",V(0,1,0)),("XY",V(0,0,1)),("none",None)]:
        s=o.mirror(V(0,0,0),n) if n else o
        bb1,bb2=s.BoundBox,m.BoundBox
        d=max(abs(a-b) for a,b in zip((bb1.XMin,bb1.YMin,bb1.ZMin,bb1.XMax,bb1.YMax,bb1.ZMax),(bb2.XMin,bb2.YMin,bb2.ZMin,bb2.XMax,bb2.YMax,bb2.ZMax)))
        if best is None or d<best[1]: best=(nm,d,s)
    nm,d,s=best
    try: c=s.common(m).Volume
    except Exception as e: c=-1
    print("  MIR",base,nm,"bbdiff %.4f"%d,"vol o %.3f m %.3f common %.3f"%(o.Volume,m.Volume,c))
