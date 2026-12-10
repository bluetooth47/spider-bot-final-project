import Part, FreeCAD as App, numpy as np
V=App.Vector
for n in ["B_EndLegs_Shape","B_MidLegs_Shape"]:
    s=Part.read("/tmp/legfix/out/%s.brep"%n)
    so=s.Solids[0]; c=so.CenterOfMass
    ax=so.PrincipalProperties["ThirdAxisOfInertia"]  # long axis = smallest moment? pick by bbox extent
    best=None
    for k in ("FirstAxisOfInertia","SecondAxisOfInertia","ThirdAxisOfInertia"):
        a=so.PrincipalProperties[k]; pr=[ (v.Point-c).dot(a) for v in so.Vertexes]
        L=max(pr)-min(pr)
        if best is None or L>best[0]: best=(L,a,min(pr),max(pr))
    L,a,lo,hi=best
    print("  ",n,"bbox",[round(x,1) for x in (s.BoundBox.XLength,s.BoundBox.YLength,s.BoundBox.ZLength)],"long axis",tuple(round(x,3) for x in a),"len %.1f"%L)
    rows=[]
    for t in np.linspace(lo+1,hi-1,60):
        p=c+a*t
        try:
            ws=so.slice(a,p.dot(a))
            area=0; dims=[]
            for w in ws:
                if w.isClosed():
                    f=Part.Face(w); area+=f.Area
                    bb=f.BoundBox; dims.append(round(f.Area,1))
            rows.append((t,area,len(ws),dims))
        except Exception as e: rows.append((t,-1,0,str(e)[:30]))
    for t,ar,nw,dims in rows: print("   t=%6.1f area %7.2f loops %d %s"%(t,ar,nw,dims))
