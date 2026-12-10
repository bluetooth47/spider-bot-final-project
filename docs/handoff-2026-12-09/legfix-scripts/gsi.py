exec(open("/tmp/legfix/common.py").read())
for n in ["G_EndLegs_Shape","G_MidLegs_Shape"]:
    s=Part.read("/tmp/legfix/src/%s.brep"%n)
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.03,AngularDeflection=0.2,Relative=False)
    si=m.getSelfIntersections()
    pts=[p[2] for p in si]
    print("   ",n,"pairs",len(si),flush=True)
    seen=[]
    for p in pts:
        if any((p-q).Length<1 for q in seen): continue
        seen.append(p)
        fs=sorted(((f.distToShape(Part.Vertex(p))[0],i,round(f.Area,3),f.Surface.__class__.__name__) for i,f in enumerate(s.Faces)))[:3]
        print("    at",tuple(round(c,2) for c in p),fs,flush=True)
    print("    bbox",s.BoundBox)
